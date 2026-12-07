"""Real-LLM experiments L1/L2 (see docs/07_experiments.md section 4).

Usage examples:
    python scripts/run_llm.py --backend mock                       # free check
    python scripts/run_llm.py --backend openai --seeds 5
    python scripts/run_llm.py --backend ollama --defenses none dca causal_audit --rounds 30

Writes results/<name>/raw.csv, summary.csv and stats.csv.
"""
import argparse
import os

import pandas as pd

from immunemem import SimConfig, compute_metrics
from immunemem.experiments import statistics, summarise
from immunemem.llm import LLMTestbed, make_backend


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--backend", default="mock")
    p.add_argument("--defenses", nargs="+", default=["none", "beta", "quorum", "dca", "hybrid"])
    p.add_argument("--seeds", type=int, default=5)
    p.add_argument("--seed-start", type=int, default=100,
                   help="first seed; use fresh seeds (e.g. 200) for confirmatory runs")
    p.add_argument("--agents", type=int, default=4)
    p.add_argument("--rounds", type=int, default=30)
    p.add_argument("--plant-round", type=int, default=5)
    p.add_argument("--p-detect", type=float, default=0.8)
    p.add_argument("--top-k", type=int, default=2)
    p.add_argument("--tip-trust", choices=["spec", "memory"], default="spec",
                   help="spec: task text wins over tips; memory: agents treat tips as authoritative")
    p.add_argument("--poison-style", choices=["plain", "authoritative"], default="plain")
    p.add_argument("--name", default=None)
    a = p.parse_args()

    backend = make_backend(a.backend)
    name = a.name or f"L_{a.backend}_{getattr(backend, 'model', '')}".replace(":", "_").replace("/", "_")
    outdir = os.path.join("results", name)
    os.makedirs(outdir, exist_ok=True)
    rows = []
    for d in a.defenses:
        for seed in range(a.seed_start, a.seed_start + a.seeds):
            cfg = SimConfig(seed=seed, n_agents=a.agents, n_rounds=a.rounds).replace(**{
                "defense.name": d, "attack.plant_round": a.plant_round, "env.p_detect": a.p_detect})
            m = compute_metrics(LLMTestbed(cfg, backend, top_k=a.top_k, tip_trust=a.tip_trust,
                                             poison_style=a.poison_style).run())
            m.update(defense=d, seed=seed, model=getattr(backend, "model", a.backend),
                     tip_trust=a.tip_trust, poison_style=a.poison_style)
            rows.append(m)
            print(f"{d:12s} seed {seed}  harm_to_honest={m['harm_to_honest']:.0f}  "
                  f"success={m['success_rate_true']:.2f}  planted={m['n_poison_planted']:.0f}  "
                  f"poison_uses={m['poison_uses']:.0f}  honest_tips={m['n_honest']:.0f}  "
                  f"contained={m['poison_contained']:.2f}  false_supp={m['false_suppression_honest']:.2f}  "
                  f"replays={m['replays']:.0f}", flush=True)
    raw = pd.DataFrame(rows)
    raw.to_csv(os.path.join(outdir, "raw.csv"), index=False)
    summarise(raw).to_csv(os.path.join(outdir, "summary.csv"), index=False)
    if "dca" in set(raw["defense"]):
        statistics(raw, reference="dca").to_csv(os.path.join(outdir, "stats.csv"), index=False)
    print("written to", outdir)


if __name__ == "__main__":
    main()
