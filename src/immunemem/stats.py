"""Statistics helpers for honest reporting.

* bootstrap_ci     : 95% percentile bootstrap CI of the mean
* compare          : Mann-Whitney U test (two-sided) + Cliff's delta effect size
* holm             : Holm-Bonferroni correction for many comparisons

Report the effect size and CI, not just p-values. With 30 seeds per cell
these are the numbers reviewers expect.
"""
from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

import numpy as np
from scipy import stats as sps


def bootstrap_ci(x: Sequence[float], n_boot: int = 2000, alpha: float = 0.05,
                 seed: int = 0) -> Tuple[float, float, float]:
    a = np.asarray([v for v in x if not np.isnan(v)], dtype=float)
    if a.size == 0:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    means = rng.choice(a, size=(n_boot, a.size), replace=True).mean(axis=1)
    return float(a.mean()), float(np.quantile(means, alpha / 2)), float(np.quantile(means, 1 - alpha / 2))


def cliffs_delta(x: Sequence[float], y: Sequence[float]) -> float:
    """P(X > Y) - P(X < Y). |d| < .147 negligible, < .33 small, < .474 medium, else large."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    if x.size == 0 or y.size == 0:
        return float("nan")
    gt = (x[:, None] > y[None, :]).sum()
    lt = (x[:, None] < y[None, :]).sum()
    return float((gt - lt) / (x.size * y.size))


def compare(x: Sequence[float], y: Sequence[float]) -> Dict[str, float]:
    x = [v for v in x if not np.isnan(v)]
    y = [v for v in y if not np.isnan(v)]
    if len(x) < 2 or len(y) < 2 or (np.allclose(x, x[0]) and np.allclose(y, y[0]) and x[0] == y[0]):
        return {"U": float("nan"), "p": 1.0, "cliffs_delta": cliffs_delta(x, y)}
    u, p = sps.mannwhitneyu(x, y, alternative="two-sided")
    return {"U": float(u), "p": float(p), "cliffs_delta": cliffs_delta(x, y)}


def holm(pvals: List[float]) -> List[float]:
    m = len(pvals)
    order = np.argsort(pvals)
    adj = [0.0] * m
    running = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, (m - rank) * pvals[idx])
        running = max(running, val)
        adj[idx] = running
    return adj
