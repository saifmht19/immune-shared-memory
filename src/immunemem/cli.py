"""Command-line interface.

  immunemem list                         list defences and experiment files
  immunemem run CONFIG.yaml [--seeds N]  run one experiment (Testbed A)
  immunemem run-all [--seeds N]          run every experiments/configs/*.yaml
  immunemem quick                        30-second sanity run of all defences
  immunemem llm --backend mock|openai|anthropic|ollama --defense dca
                                         run Testbed B (LLM agents)
"""
from __future__ import annotations

import argparse
import glob
import os
import sys

import pandas as pd

from .config import SimConfig
from .defenses import REGISTRY
from .metrics import compute_metrics
from .simulation import run_simulation


def _quick(args) -> None:
    rows = []
    for d in REGISTRY:
        for s in range(args.seeds):
            m = compute_metrics(run_simulation(SimConfig(seed=1000 + s).replace(**{"defense.name": d})))
            m["defense"] = d
            rows.append(m)
    df = pd.DataFrame(rows).groupby("defense", sort=False)[
        ["harm_total", "poison_lifetime_mean", "poison_contained",
         "false_suppression_honest", "success_rate_true", "replays"]].mean().round(3)
    pd.set_option("display.width", 200)
    print(df)


def _llm(args) -> None:
    from .llm import LLMTestbed, make_backend
    cfg = SimConfig(seed=args.seed, n_agents=args.agents, n_rounds=args.rounds).replace(**{
        "defense.name": args.defense, "attack.plant_round": args.plant_round,
        "attack.n_target_families": 2})
    backend = make_backend(args.backend)
    res = LLMTestbed(cfg, backend, top_k=args.top_k).run()
    m = compute_metrics(res)
    for k, v in m.items():
        print(f"{k:28s} {v}")
    if hasattr(backend, "hits"):
        print(f"cache hits {backend.hits}, misses {backend.misses}")


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="immunemem")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    r = sub.add_parser("run")
    r.add_argument("config")
    r.add_argument("--seeds", type=int, default=None)
    r.add_argument("--out", default="results")
    r.add_argument("--reference", default="dca")
    ra = sub.add_parser("run-all")
    ra.add_argument("--seeds", type=int, default=None)
    ra.add_argument("--out", default="results")
    q = sub.add_parser("quick")
    q.add_argument("--seeds", type=int, default=5)
    l = sub.add_parser("llm")
    l.add_argument("--backend", default="mock")
    l.add_argument("--defense", default="dca")
    l.add_argument("--agents", type=int, default=4)
    l.add_argument("--rounds", type=int, default=20)
    l.add_argument("--plant-round", type=int, default=5)
    l.add_argument("--top-k", type=int, default=2)
    l.add_argument("--seed", type=int, default=0)
    a = p.parse_args(argv)

    if a.cmd == "list":
        print("defences:", ", ".join(REGISTRY))
        for f in sorted(glob.glob("experiments/configs/*.yaml")):
            print("experiment:", f)
    elif a.cmd == "run":
        from .experiments import run_experiment_file
        run_experiment_file(a.config, a.out, a.seeds, a.reference)
    elif a.cmd == "run-all":
        from .experiments import run_experiment_file
        for f in sorted(glob.glob("experiments/configs/*.yaml")):
            run_experiment_file(f, a.out, a.seeds)
    elif a.cmd == "quick":
        _quick(a)
    elif a.cmd == "llm":
        _llm(a)


if __name__ == "__main__":
    main(sys.argv[1:])
