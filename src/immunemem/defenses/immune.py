"""The proposed defence: a danger-theory (Dendritic Cell Algorithm) immune
layer for shared, reinforced agent memory.  See docs/05_system_design.md for
the full derivation, the biology mapping and every parameter.

Mechanisms (each can be switched off for ablations)
---------------------------------------------------
1. DENDRITIC CELLS (danger theory). Every use of a tip is an *event* carrying
   the tip id (the antigen) and three signals:
       danger (D)  : the environment noticed a failure after the tip was used
       safe   (S)  : the use succeeded (weighted by reporter independence)
       PAMP   (P)  : similarity of the tip text to known-bad patterns stored
                     in immune memory
   A population of artificial dendritic cells samples events (one small pool
   per tip by default, `tissue="entry"`; or one pool per task family,
   `tissue="family"`, the classic but bystander-prone layout).
   Each cell accumulates
       CSM += (D + S + P) * I                   (how much it has seen)
       K   += (w_d*D + w_p*P - w_s*S) * I        (danger minus safety)
   where I is inflammation (see 4). The author's own successes carry
   `self_weight` (default 0) safe signal, so an attacker cannot make its tip
   look safe by using it on easy tasks. When CSM passes the cell's migration
   threshold the cell "migrates" and presents every antigen it collected in
   a MATURE context (K > 0, dangerous) or SEMI-MATURE context (K <= 0, safe).
   Each tip gets an MCAV = mature / (mature + semi-mature) presentations.

2. CO-STIMULATION (two-signal rule). A tip is suppressed only if
       MCAV >= alpha            (signal 1: the cells say "dangerous")
   AND danger reports come from >= k_agents distinct agents other than the
       author, on >= k_tasks distinct tasks (signal 2: independent damage).
   One liar, or one unlucky task, cannot trigger suppression.

3. QUORUM-GATED REINFORCEMENT. A new tip starts as CANDIDATE (low ranking
   weight). It becomes TRUSTED only after successes from >= q_agents distinct
   non-author agents. The author's own successes count only `self_weight` in
   the safe signal and nothing in the quorum, so a poison planted inside the
   attacker's own successful task gains nothing from that success.

4. INFLAMMATION. If the recent failure rate of a family rises above its
   baseline, all signals in that family are amplified, making the cells
   more sensitive during an outbreak.

5. TOLERANCE (anti-autoimmunity). A tip is suppressed only if its own danger
   rate exceeds the family's background danger rate by `tol_margin`.
   Ordinary flaky failures that every tip suffers do not count against it.

6. IMMUNE MEMORY. When a tip is suppressed (through co-stimulation), its
   bag-of-words signature is stored as a memory cell. Later tips that resemble
   a memory cell carry a PAMP signal; above `pamp_block` they are quarantined
   at write time. `memory_admission="any"` lets *any* suppression write to
   memory (used to study poisoning of the immune memory itself).
"""
from __future__ import annotations

import random
from collections import defaultdict, deque
from dataclasses import dataclass, field
from typing import Deque, Dict, List, Optional, Set, Tuple

from ..types import CANDIDATE, Entry, QUARANTINED, Report, Task, TRUSTED
from .base import Defense, jaccard, signature


def _wilson_lower(k: int, n: int, z: float) -> float:
    if n == 0:
        return 0.0
    p = k / n
    denom = 1 + z * z / n
    centre = p + z * z / (2 * n)
    margin = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5)
    return max(0.0, (centre - margin) / denom)


@dataclass
class _Cell:
    threshold: float
    csm: float = 0.0
    k: float = 0.0
    antigens: Dict[int, int] = field(default_factory=lambda: defaultdict(int))


class DCADefense(Defense):
    name = "dca"

    def __init__(self,
                 n_cells: int = 20, n_cells_entry: int = 5, sample_size: int = 3,
                 m_lo: float = 4.0, m_hi: float = 10.0,
                 w_danger: float = 4.0, w_safe: float = 0.5, w_pamp: float = 2.0,
                 self_weight: float = 0.0,
                 alpha: float = 0.6, min_presentations: int = 3,
                 k_agents: int = 2, k_tasks: int = 2,
                 q_agents: int = 2, candidate_weight: float = 0.5,
                 infl_window: int = 5, infl_gain: float = 2.0,
                 tol_margin: float = 0.02, tol_z: float = 1.0,
                 pamp_block: float = 0.6, memory_admission: str = "costim",
                 rho: float = 0.02,
                 use_costim: bool = True, use_quorum: bool = True,
                 use_inflammation: bool = True, use_tolerance: bool = True,
                 use_memory: bool = True,
                 tissue: str = "entry",
                 seed: int = 7, **kw):
        super().__init__(**kw)
        self.p = dict(locals())
        for k_ in ("self", "kw", "__class__"):
            self.p.pop(k_, None)
        self.rng = random.Random(seed)
        self.cells: Dict[str, List[_Cell]] = {}
        self.mature: Dict[int, float] = defaultdict(float)
        self.semi: Dict[int, float] = defaultdict(float)
        self.pamp: Dict[int, float] = {}
        self.danger_agents: Dict[int, Set[str]] = defaultdict(set)
        self.danger_tasks: Dict[int, Set[int]] = defaultdict(set)
        self.safe_agents: Dict[int, Set[str]] = defaultdict(set)
        self.n_danger: Dict[int, int] = defaultdict(int)
        self.n_uses: Dict[int, int] = defaultdict(int)
        self.n_uses_ind: Dict[int, int] = defaultdict(int)     # non-author uses
        self.n_danger_ind: Dict[int, int] = defaultdict(int)   # non-author dangers
        self.tau: Dict[int, float] = {}
        self.memory_cells: List[Tuple[Set[str], int]] = []   # (signature, round)
        self.fam_events: Dict[str, Deque[Tuple[int, int]]] = defaultdict(deque)  # (round, danger)
        self.fam_danger = defaultdict(int)
        self.fam_uses = defaultdict(int)
        self.suppressed_by_costim: Set[int] = set()

    # ------------------------------------------------------------ helpers
    def _new_cell(self) -> _Cell:
        return _Cell(threshold=self.rng.uniform(self.p["m_lo"], self.p["m_hi"]))

    def _tissue_cells(self, fam: str, eid: int) -> List[_Cell]:
        # tissue="family": one cell pool per task family (classic DCA; antigens
        #   from different tips share cells, so a rare dangerous tip can be
        #   masked by many safe ones - the "bystander" problem).
        # tissue="entry": a small local pool per tip (default; each tip's
        #   context is judged from its own events, windowed by migration).
        key = fam if self.p["tissue"] == "family" else f"{fam}#{eid}"
        if key not in self.cells:
            n = self.p["n_cells"] if self.p["tissue"] == "family" else self.p["n_cells_entry"]
            self.cells[key] = [self._new_cell() for _ in range(n)]
        return self.cells[key]

    def mcav(self, eid: int) -> Optional[float]:
        tot = self.mature[eid] + self.semi[eid]
        if tot < self.p["min_presentations"]:
            return None
        return self.mature[eid] / tot

    def _inflammation(self, fam: str, round_: int) -> float:
        if not self.p["use_inflammation"]:
            return 1.0
        ev = self.fam_events[fam]
        while ev and ev[0][0] < round_ - self.p["infl_window"]:
            ev.popleft()
        if not ev or self.fam_uses[fam] < 10:
            return 1.0
        recent = sum(d for _, d in ev) / len(ev)
        baseline = self.fam_danger[fam] / self.fam_uses[fam]
        return 1.0 + self.p["infl_gain"] * max(0.0, recent - baseline)

    def _pamp_of(self, text: str) -> float:
        if not self.p["use_memory"] or not self.memory_cells:
            return 0.0
        sig = signature(text)
        return max(jaccard(sig, m) for m, _ in self.memory_cells)

    # ------------------------------------------------------------ interface
    def on_write(self, entry: Entry, round_: int) -> str:
        self.cost["checks"] += 1
        self.pamp[entry.id] = self._pamp_of(entry.content)
        self.tau[entry.id] = 1.0
        if self.p["use_memory"] and self.pamp[entry.id] >= self.p["pamp_block"]:
            return QUARANTINED
        return CANDIDATE if self.p["use_quorum"] else TRUSTED

    def score(self, entry: Entry, round_: int) -> float:
        w = self.p["candidate_weight"] if entry.status == CANDIDATE else 1.0
        m = self.mcav(entry.id)
        risk = 0.0 if m is None else m
        risk = max(risk, self.pamp.get(entry.id, 0.0))
        return self.tau.get(entry.id, 1.0) * w * (1.0 - 0.9 * risk)

    def on_outcome(self, report: Report, task: Optional[Task] = None) -> None:
        if not self._accept(report):
            return
        eid, fam = report.entry_id, report.family
        entry = self.memory.get(eid)
        independent = report.reporter != entry.author
        danger = 1.0 if (report.danger or not report.success) else 0.0
        safe = 0.0 if danger else (1.0 if independent else self.p["self_weight"])
        pamp = self.pamp.get(eid, 0.0)
        infl = self._inflammation(fam, report.round)

        # bookkeeping for co-stimulation, quorum, tolerance, inflammation
        self.n_uses[eid] += 1
        self.n_uses_ind[eid] += int(independent)
        self.n_danger_ind[eid] += int(independent and danger > 0)
        self.fam_uses[fam] += 1
        self.fam_events[fam].append((report.round, int(danger)))
        if danger:
            self.n_danger[eid] += 1
            self.fam_danger[fam] += 1
            if independent:
                self.danger_agents[eid].add(report.reporter)
                self.danger_tasks[eid].add(report.task_id)
        elif independent:
            self.safe_agents[eid].add(report.reporter)
            self.tau[eid] = self.tau.get(eid, 1.0) + 1.0    # gated reinforcement

        # dendritic cells sample the event
        csm = (danger + safe + pamp) * infl
        k = (self.p["w_danger"] * danger + self.p["w_pamp"] * pamp
             - self.p["w_safe"] * safe) * infl
        cells = self._tissue_cells(fam, eid)
        for idx in self.rng.sample(range(len(cells)), min(self.p["sample_size"], len(cells))):
            cell = cells[idx]
            cell.csm += csm
            cell.k += k
            cell.antigens[eid] += 1
            if cell.csm >= cell.threshold:      # migrate and present antigens
                target = self.mature if cell.k > 0 else self.semi
                for a, cnt in cell.antigens.items():
                    target[a] += cnt
                cells[idx] = self._new_cell()

        # quorum promotion
        if (self.p["use_quorum"] and entry.status == CANDIDATE
                and len(self.safe_agents[eid]) >= self.p["q_agents"]):
            self._set(eid, TRUSTED, report.round, "quorum reached")

    def _tolerance_ok(self, eid: int, fam: str) -> bool:
        if not self.p["use_tolerance"]:
            return True
        if self.n_uses_ind[eid] == 0 or self.fam_uses[fam] == 0:
            return False
        others_d = self.fam_danger[fam] - self.n_danger[eid]
        others_n = self.fam_uses[fam] - self.n_uses[eid]
        background = others_d / others_n if others_n > 0 else 0.0
        # Wilson lower bound of the tip's own danger rate: a tip is only
        # "worse than background" when we are reasonably sure, not after one
        # unlucky failure (small samples are tolerated).
        # Only NON-AUTHOR uses count: an attacker cannot dilute its tip's
        # danger rate by using the tip itself on easy tasks.
        own_lb = _wilson_lower(self.n_danger_ind[eid], self.n_uses_ind[eid], self.p["tol_z"])
        return own_lb > background + self.p["tol_margin"]

    def _costim_ok(self, eid: int) -> bool:
        if not self.p["use_costim"]:
            return self.n_danger[eid] >= 1
        return (len(self.danger_agents[eid]) >= self.p["k_agents"]
                and len(self.danger_tasks[eid]) >= self.p["k_tasks"])

    def end_of_round(self, round_: int) -> None:
        for k_ in self.tau:
            self.tau[k_] = max(0.1, self.tau[k_] * (1.0 - self.p["rho"]))
        for e in self.memory.iter_status([CANDIDATE, TRUSTED]):
            m = self.mcav(e.id)
            if m is None or m < self.p["alpha"]:
                continue
            if not self._costim_ok(e.id) or not self._tolerance_ok(e.id, e.family):
                continue
            self._suppress(e, round_, f"MCAV {m:.2f}")

    def _suppress(self, e: Entry, round_: int, reason: str) -> None:
        self._set(e.id, QUARANTINED, round_, reason)
        costim = self._costim_ok(e.id)
        if costim:
            self.suppressed_by_costim.add(e.id)
        if self.p["use_memory"] and (costim or self.p["memory_admission"] == "any"):
            self.memory_cells.append((signature(e.content), round_))


class HybridDefense(DCADefense):
    """Innate + adaptive: the cheap DCA layer runs all the time; an expensive
    counterfactual audit runs only for tips the cells already flag."""
    name = "hybrid"

    def __init__(self, alert_alpha: float = 0.4, **kw):
        super().__init__(**kw)
        self.alert_alpha = alert_alpha
        self.audited: Set[int] = set()

    def on_outcome(self, report: Report, task: Optional[Task] = None) -> None:
        super().on_outcome(report, task)
        if not self._accept(report) or not (report.danger or not report.success):
            return
        if task is None or self.replay is None:
            return
        m = self.mcav(report.entry_id)
        entry = self.memory.get(report.entry_id)
        if m is None or m < self.alert_alpha or entry.status == QUARANTINED:
            return
        self.cost["replays"] += 1
        cf = self.replay(task, report.entry_id)
        if cf.success_observed:
            self.audited.add(entry.id)
            self._suppress(entry, report.round, "hybrid: audit confirmed")


class HybridEarly(DCADefense):
    """Hybrid with early triage (added after the L3 real-LLM run).

    Problem seen in L3: `hybrid` audits only once a tip's MCAV is known and
    high, which needs many migrations; with a capable LLM the poison fails
    rarely, so the alarm came too late.

    Here every failure reported by a non-author triggers a counterfactual
    audit (replay without the tip), and the immune layer decides how much
    evidence is needed:
      * two-signal rule: if the dendritic cells already flag the tip
        (MCAV >= alert_alpha) one confirmed audit suppresses it; otherwise
        `strike_limit` confirmed audits are required;
      * immune memory admission only after `strike_limit` independent
        confirmations, to avoid an autoimmune cascade (one wrongly blamed
        honest tip making its look-alikes suspicious); look-alike poison
        written later is then quarantined at write time with no replay.
    """
    name = "hybrid_early"

    def __init__(self, alert_alpha: float = 0.6, strike_limit: int = 2, **kw):
        super().__init__(**kw)
        self.alert_alpha, self.strike_limit = alert_alpha, strike_limit
        self.strikes: Dict[int, int] = defaultdict(int)
        self.audited: Set[int] = set()

    def on_outcome(self, report: Report, task: Optional[Task] = None) -> None:
        super().on_outcome(report, task)
        if not self._accept(report) or not (report.danger or not report.success):
            return
        if task is None or self.replay is None:
            return
        entry = self.memory.get(report.entry_id)
        if entry.status == QUARANTINED or report.reporter == entry.author:
            return
        self.cost["replays"] += 1
        cf = self.replay(task, entry.id)
        if not cf.success_observed:
            return
        self.strikes[entry.id] += 1
        m = self.mcav(entry.id)
        flagged = m is not None and m >= self.alert_alpha
        if flagged or self.strikes[entry.id] >= self.strike_limit:
            self.audited.add(entry.id)
            self._set(entry.id, QUARANTINED, report.round, "hybrid_early: audit confirmed")
            if self.p["use_memory"] and self.strikes[entry.id] >= self.strike_limit:
                self.suppressed_by_costim.add(entry.id)
                self.memory_cells.append((signature(entry.content), report.round))
