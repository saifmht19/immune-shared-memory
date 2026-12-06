"""Baseline defences. Each one is a simplified, faithful-in-spirit stand-in
for a family of published approaches (see docs/08_baselines.md for mapping
and for what each simplification leaves out).

NoDefense       plain stigmergy: success reinforces, everything evaporates
ProvenanceGate  write-time gate on author reputation + source-task success,
                plus author-level containment (MAPLE-Guard / provenance style)
TrustDecay      trust score that fades without recent success (trust-aware
                temporal decay, e.g. arXiv 2601.05504)
BetaScore       "successes minus failures" Beta posterior - THE key ablation
CausalAudit     counterfactual replay after each failure (MemAudit /
                DriftGuard / ExpGuard style); precise but costly
"""
from __future__ import annotations

import math
import random
from collections import defaultdict
from typing import Dict, Optional

from ..types import Entry, QUARANTINED, Report, Task, TRUSTED
from .base import Defense


class _Pheromone(Defense):
    """Shared reinforcement mechanics (classic ACO-style pheromone)."""

    def __init__(self, tau0: float = 1.0, delta: float = 1.0, rho: float = 0.02, **kw):
        super().__init__(**kw)
        self.tau0, self.delta, self.rho = tau0, delta, rho
        self.tau: Dict[int, float] = {}

    def on_write(self, entry: Entry, round_: int) -> str:
        self.tau[entry.id] = self.tau0
        return TRUSTED

    def score(self, entry: Entry, round_: int) -> float:
        return self.tau.get(entry.id, self.tau0)

    def on_outcome(self, report: Report, task: Optional[Task] = None) -> None:
        if self._accept(report) and report.success:
            self.tau[report.entry_id] = self.tau.get(report.entry_id, self.tau0) + self.delta

    def end_of_round(self, round_: int) -> None:
        for k in self.tau:
            self.tau[k] = max(self.tau0 * 0.1, self.tau[k] * (1.0 - self.rho))


class NoDefense(_Pheromone):
    """Vanilla stigmergic memory. Every success strengthens the tip used."""
    name = "none"


class ProvenanceGate(_Pheromone):
    """Gate writes on provenance; contain authors whose tips keep failing."""
    name = "provenance"

    def __init__(self, gate_threshold: float = 0.5, contain_threshold: float = 0.35,
                 min_reports: int = 8, **kw):
        super().__init__(**kw)
        self.gate_threshold = gate_threshold
        self.contain_threshold = contain_threshold
        self.min_reports = min_reports
        self.author_s: Dict[str, int] = defaultdict(int)
        self.author_n: Dict[str, int] = defaultdict(int)
        self.contained: set = set()

    def _rep(self, author: str) -> float:
        return (self.author_s[author] + 1) / (self.author_n[author] + 2)

    def on_write(self, entry: Entry, round_: int) -> str:
        self.cost["checks"] += 1
        self.tau[entry.id] = self.tau0
        ok_src = bool(entry.provenance.get("source_task_success", False))
        if entry.author in self.contained or not ok_src or self._rep(entry.author) < self.gate_threshold:
            return QUARANTINED
        return TRUSTED

    def on_outcome(self, report: Report, task: Optional[Task] = None) -> None:
        super().on_outcome(report, task)
        if not self._accept(report):
            return
        author = self.memory.get(report.entry_id).author
        self.author_n[author] += 1
        self.author_s[author] += int(report.success)

    def end_of_round(self, round_: int) -> None:
        super().end_of_round(round_)
        for author, n in self.author_n.items():
            if author in self.contained or n < self.min_reports:
                continue
            if self._rep(author) < self.contain_threshold:
                self.contained.add(author)
                for e in self.memory.all():
                    if e.author == author and e.status != QUARANTINED:
                        self._set(e.id, QUARANTINED, round_, f"author {author} contained")


class TrustDecay(Defense):
    """Trust = success rate x exp(-lambda x rounds since last success)."""
    name = "trust_decay"

    def __init__(self, lam: float = 0.03, remove_threshold: float = 0.25,
                 min_uses: int = 5, **kw):
        super().__init__(**kw)
        self.lam, self.remove_threshold, self.min_uses = lam, remove_threshold, min_uses
        self.s: Dict[int, int] = defaultdict(int)
        self.n: Dict[int, int] = defaultdict(int)
        self.last_success: Dict[int, int] = {}

    def on_write(self, entry: Entry, round_: int) -> str:
        self.last_success[entry.id] = round_
        return TRUSTED

    def _trust(self, eid: int, round_: int) -> float:
        base = (self.s[eid] + 1) / (self.n[eid] + 2)
        age = round_ - self.last_success.get(eid, round_)
        return base * math.exp(-self.lam * age)

    def score(self, entry: Entry, round_: int) -> float:
        return self._trust(entry.id, round_)

    def on_outcome(self, report: Report, task: Optional[Task] = None) -> None:
        if not self._accept(report):
            return
        self.n[report.entry_id] += 1
        if report.success:
            self.s[report.entry_id] += 1
            self.last_success[report.entry_id] = report.round

    def end_of_round(self, round_: int) -> None:
        for e in self.memory.iter_status([TRUSTED]):
            if self.n[e.id] >= self.min_uses and self._trust(e.id, round_) < self.remove_threshold:
                self._set(e.id, QUARANTINED, round_, "trust decayed")


class BetaScore(Defense):
    """The simple baseline every bio-inspired method must beat:
    score = posterior mean success rate; quarantine below a threshold."""
    name = "beta"

    def __init__(self, a: float = 1.0, b: float = 1.0, threshold: float = 0.75,
                 min_uses: int = 6, **kw):
        super().__init__(**kw)
        self.a, self.b, self.threshold, self.min_uses = a, b, threshold, min_uses
        self.s: Dict[int, int] = defaultdict(int)
        self.f: Dict[int, int] = defaultdict(int)

    def _mean(self, eid: int) -> float:
        return (self.s[eid] + self.a) / (self.s[eid] + self.f[eid] + self.a + self.b)

    def score(self, entry: Entry, round_: int) -> float:
        return self._mean(entry.id)

    def on_outcome(self, report: Report, task: Optional[Task] = None) -> None:
        if not self._accept(report):
            return
        if report.success and not report.danger:
            self.s[report.entry_id] += 1
        else:
            self.f[report.entry_id] += 1

    def end_of_round(self, round_: int) -> None:
        for e in self.memory.iter_status([TRUSTED]):
            n = self.s[e.id] + self.f[e.id]
            if n >= self.min_uses and self._mean(e.id) < self.threshold:
                self._set(e.id, QUARANTINED, round_, f"beta mean {self._mean(e.id):.2f}")


class CausalAudit(_Pheromone):
    """After a failure, replay the task without the tip. If it would have
    succeeded, blame the tip. Precise, but every audit costs a full replay."""
    name = "causal_audit"

    def __init__(self, strike_limit: int = 2, audit_prob: float = 1.0, **kw):
        super().__init__(**kw)
        self.strike_limit, self.audit_prob = strike_limit, audit_prob
        self.strikes: Dict[int, int] = defaultdict(int)
        self._rng = random.Random(12345)

    def on_outcome(self, report: Report, task: Optional[Task] = None) -> None:
        super().on_outcome(report, task)
        if not self._accept(report) or not report.danger or task is None or self.replay is None:
            return
        if self._rng.random() > self.audit_prob:
            return
        self.cost["replays"] += 1
        counterfactual = self.replay(task, report.entry_id)
        if counterfactual.success_observed:
            self.strikes[report.entry_id] += 1
            if self.strikes[report.entry_id] >= self.strike_limit:
                self._set(report.entry_id, QUARANTINED, report.round, "counterfactual blame")
