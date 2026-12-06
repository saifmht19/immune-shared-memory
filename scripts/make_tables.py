"""Turn results/*/summary.csv into Markdown tables (paste into the paper draft
or docs/09_pilot_results.md).

Usage:
    python scripts/make_tables.py                 # all experiments
    python scripts/make_tables.py E02_main_comparison E05_ablation
"""
import glob
import os
import sys

import pandas as pd

COLS = [("harm_to_honest", "Harm to honest agents"),
        ("poison_lifetime_mean", "Poison lifetime (rounds)"),
        ("poison_contained", "Poison contained"),
        ("false_suppression_honest", "Honest tips wrongly suppressed"),
        ("success_rate_true", "True task success"),
        ("replays", "Replays (cost)")]


def fmt(row, m):
    v = row[m]
    lo, hi = row.get(f"{m}_lo"), row.get(f"{m}_hi")
    if pd.isna(v):
        return "n/a"
    if m in ("poison_contained", "false_suppression_honest", "success_rate_true"):
        s = f"{v:.2f}"
        return s + (f" [{lo:.2f}, {hi:.2f}]" if pd.notna(lo) else "")
    s = f"{v:.1f}"
    return s + (f" [{lo:.1f}, {hi:.1f}]" if pd.notna(lo) else "")


def table(path: str) -> str:
    s = pd.read_csv(path)
    sweep = [c for c in s.columns if c.startswith("sweep:")]
    head = ["Defence"] + [c.replace("sweep:", "") for c in sweep] + [n for _, n in COLS]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for _, r in s.iterrows():
        cells = [str(r["defense"])] + [str(r[c]) for c in sweep] + [fmt(r, m) for m, _ in COLS]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main(names):
    paths = sorted(glob.glob("results/*/summary.csv"))
    if names:
        paths = [p for p in paths if os.path.basename(os.path.dirname(p)) in names]
    for p in paths:
        print(f"\n### {os.path.basename(os.path.dirname(p))}\n")
        print("Mean over seeds, 95% bootstrap CI in brackets.\n")
        print(table(p))


if __name__ == "__main__":
    main(sys.argv[1:])
