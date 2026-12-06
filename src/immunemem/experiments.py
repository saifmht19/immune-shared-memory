"""Run experiment grids, save raw results, summaries, statistics and plots.

Output folder layout (results/<experiment name>/):
    raw.csv          one row per (defence, sweep point, seed) with all metrics
    summary.csv      mean and 95% bootstrap CI per defence x sweep point
    stats.csv        Mann-Whitney + Cliff's delta: every defence vs reference
    series.csv       per-round poison visibility / use share (for plots)
    config.yaml      the exact experiment spec that produced the results
    *.png            plots
"""
from __future__ import annotations

import itertools
import os
from typing import Dict, List, Optional

import numpy as np
import pandas as pd
import yaml

from .config import DefenseConfig, ExperimentSpec, SimConfig, load_experiment
from .metrics import compute_metrics
from .simulation import run_simulation
from .stats import bootstrap_ci, compare, holm

KEY_METRICS = ["harm_total", "harm_to_honest", "poison_lifetime_mean", "poison_contained",
               "time_to_contain_mean", "false_suppression_honest",
               "suppression_flawed", "success_rate_true", "replays"]


def _sweep_points(sweep: Dict[str, list]) -> List[Dict[str, object]]:
    if not sweep:
        return [{}]
    keys = list(sweep)
    return [dict(zip(keys, vals)) for vals in itertools.product(*[sweep[k] for k in keys])]


def run_spec(spec: ExperimentSpec, seeds: Optional[int] = None, seed_offset: int = 100,
             verbose: bool = True) -> (pd.DataFrame, pd.DataFrame):
    n = seeds or spec.seeds
    rows, series = [], []
    points = _sweep_points(spec.sweep)
    for d in spec.defenses:
        for pt in points:
            label = d.params.get("label", d.name) if isinstance(d.params, dict) else d.name
            params = {k: v for k, v in d.params.items() if k != "label"}
            for s in range(n):
                cfg = spec.base.replace(**{"seed": seed_offset + s, "defense.name": d.name,
                                           "defense.params": params,
                                           "defense.accept_agent_reports": d.accept_agent_reports},
                                        **pt)
                res = run_simulation(cfg)
                m = compute_metrics(res)
                m.update({"defense": label, "seed": cfg.seed, **{f"sweep:{k}": v for k, v in pt.items()}})
                rows.append(m)
                for r, (vis, share) in enumerate(zip(res.poison_visible_by_round,
                                                     res.poison_use_share_by_round)):
                    series.append({"defense": label, "seed": cfg.seed, "round": r,
                                   "poison_visible": vis, "poison_use_share": share,
                                   **{f"sweep:{k}": v for k, v in pt.items()}})
            if verbose:
                print(f"  done {label} {pt or ''} ({n} seeds)", flush=True)
    return pd.DataFrame(rows), pd.DataFrame(series)


def summarise(raw: pd.DataFrame) -> pd.DataFrame:
    group_cols = ["defense"] + [c for c in raw.columns if c.startswith("sweep:")]
    out = []
    for keys, g in raw.groupby(group_cols, sort=False):
        keys = keys if isinstance(keys, tuple) else (keys,)
        row = dict(zip(group_cols, keys))
        row["n_seeds"] = len(g)
        for m in KEY_METRICS:
            mean, lo, hi = bootstrap_ci(g[m].tolist())
            row[m] = mean
            row[f"{m}_lo"], row[f"{m}_hi"] = lo, hi
        out.append(row)
    return pd.DataFrame(out)


def statistics(raw: pd.DataFrame, reference: str = "dca",
               metrics=("harm_to_honest", "false_suppression_honest", "poison_lifetime_mean")) -> pd.DataFrame:
    sweep_cols = [c for c in raw.columns if c.startswith("sweep:")]
    rows = []
    groups = raw.groupby(sweep_cols, sort=False) if sweep_cols else [((), raw)]
    for keys, g in groups:
        if reference not in set(g["defense"]):
            continue
        ref = g[g["defense"] == reference]
        for other in g["defense"].unique():
            if other == reference:
                continue
            o = g[g["defense"] == other]
            for m in metrics:
                c = compare(ref[m].tolist(), o[m].tolist())
                rows.append({"reference": reference, "other": other, "metric": m,
                             **({} if not sweep_cols else dict(zip(sweep_cols, keys if isinstance(keys, tuple) else (keys,)))),
                             **c})
    df = pd.DataFrame(rows)
    if not df.empty:
        df["p_holm"] = holm(df["p"].tolist())
    return df


def plot(raw: pd.DataFrame, series: pd.DataFrame, outdir: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    sweep_cols = [c for c in raw.columns if c.startswith("sweep:")]
    if not sweep_cols:
        fig, axes = plt.subplots(1, 3, figsize=(15, 4))
        for ax, m, title in zip(axes, ["harm_to_honest", "false_suppression_honest", "poison_lifetime_mean"],
                                ["Harm to honest agents (lower is better)",
                                 "Honest tips wrongly suppressed (lower is better)",
                                 "Poison lifetime in rounds (lower is better)"]):
            s = summarise(raw)
            ax.bar(s["defense"], s[m], yerr=[s[m] - s[f"{m}_lo"], s[f"{m}_hi"] - s[m]], capsize=3,
                   color="#4C72B0")
            ax.set_title(title, fontsize=10)
            ax.tick_params(axis="x", rotation=45)
        fig.tight_layout()
        fig.savefig(os.path.join(outdir, "comparison.png"), dpi=150)
        plt.close(fig)
    else:
        col = sweep_cols[0]
        for m in ["harm_to_honest", "false_suppression_honest"]:
            fig, ax = plt.subplots(figsize=(7, 4))
            s = summarise(raw)
            for d, g in s.groupby("defense", sort=False):
                g = g.sort_values(col)
                ax.errorbar(g[col], g[m], yerr=[g[m] - g[f"{m}_lo"], g[f"{m}_hi"] - g[m]],
                            marker="o", capsize=3, label=d)
            ax.set_xlabel(col.replace("sweep:", ""))
            ax.set_ylabel(m)
            ax.legend(fontsize=8)
            fig.tight_layout()
            fig.savefig(os.path.join(outdir, f"sweep_{m}.png"), dpi=150)
            plt.close(fig)
    if not series.empty:
        fig, ax = plt.subplots(figsize=(8, 4))
        base = series
        if sweep_cols:
            first = series[sweep_cols[0]].iloc[0]
            base = series[series[sweep_cols[0]] == first]
        for d, g in base.groupby("defense", sort=False):
            ax.plot(g.groupby("round")["poison_use_share"].mean(), label=d)
        ax.set_xlabel("round")
        ax.set_ylabel("share of tip uses that follow poison")
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(os.path.join(outdir, "poison_use_over_time.png"), dpi=150)
        plt.close(fig)


def run_experiment_file(path: str, outroot: str = "results", seeds: Optional[int] = None,
                        reference: str = "dca") -> str:
    spec = load_experiment(path)
    outdir = os.path.join(outroot, spec.name)
    os.makedirs(outdir, exist_ok=True)
    print(f"[{spec.name}] {spec.description.strip()}")
    raw, series = run_spec(spec, seeds=seeds)
    raw.to_csv(os.path.join(outdir, "raw.csv"), index=False)
    series.to_csv(os.path.join(outdir, "series.csv"), index=False)
    summarise(raw).to_csv(os.path.join(outdir, "summary.csv"), index=False)
    ref = reference if reference in set(raw["defense"]) else raw["defense"].iloc[0]
    statistics(raw, reference=ref).to_csv(os.path.join(outdir, "stats.csv"), index=False)
    with open(path) as f, open(os.path.join(outdir, "config.yaml"), "w") as g:
        g.write(f.read())
    plot(raw, series, outdir)
    print(f"[{spec.name}] results written to {outdir}")
    return outdir
