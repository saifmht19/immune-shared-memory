"""Bee-inspired defence: quorum to promote, stop signals to suppress.

Honeybee nest-site selection (Seeley; Reina et al.):
* Scouts that like a site recruit others; a site is chosen once a QUORUM of
  scouts is present at it at the same time.
* Scouts backing one site send STOP SIGNALS (head-butts) to scouts advertising
  a competing site; this cross-inhibition breaks deadlocks and lets the swarm
  recover from poor information.

Mapping used here
-----------------
* support(tip) = distinct non-author agents that used it successfully
* a tip is TRUSTED once support >= q_agents (quorum); before that it is a
  CANDIDATE with reduced ranking weight
* every verified failure after using a tip is a stop signal against it;
  stop signals inhibit its ranking score multiplicatively
* the tip is QUARANTINED when stop signals come from >= s_agents distinct
  agents and stop / (stop + support events) > stop_ratio
"""
from __future__ import annotations

import math
from collections import defaultdict
from typing import Dict, Optional, Set

from ..types import CANDIDATE, Entry, QUARANTINED, Report, Task, TRUSTED
from .base import Defense


class QuorumDefense(Defense):
    name = "quorum"

    def __init__(self, q_agents: int = 3, s_agents: int = 2, stop_ratio: float = 0.12,
                 stop_weight: float = 0.4, candidate_weight: float = 0.5,
                 rho: float = 0.02, **kw):
        super().__init__(**kw)
        self.q_agents, self.s_agents = q_agents, s_agents
        self.stop_ratio, self.stop_weight = stop_ratio, stop_weight
        self.candidate_weight, self.rho = candidate_weight, rho
        self.support: Dict[int, Set[str]] = defaultdict(set)
        self.stoppers: Dict[int, Set[str]] = defaultdict(set)
        self.support_events: Dict[int, float] = defaultdict(float)
        self.stop_events: Dict[int, float] = defaultdict(float)
        self.recruit: Dict[int, float] = {}

    def on_write(self, entry: Entry, round_: int) -> str:
        self.recruit[entry.id] = 1.0
        return CANDIDATE

    def score(self, entry: Entry, round_: int) -> float:
        w = self.candidate_weight if entry.status == CANDIDATE else 1.0
        return self.recruit.get(entry.id, 1.0) * w * math.exp(-self.stop_weight * self.stop_events[entry.id])

    def on_outcome(self, report: Report, task: Optional[Task] = None) -> None:
        if not self._accept(report):
            return
        eid = report.entry_id
        entry = self.memory.get(eid)
        if report.reporter == entry.author:
            return                      # authors cannot vote for their own tips
        if report.success and not report.danger:
            self.support[eid].add(report.reporter)
            self.support_events[eid] += 1
            self.recruit[eid] = self.recruit.get(eid, 1.0) + 1.0
            if entry.status == CANDIDATE and len(self.support[eid]) >= self.q_agents:
                self._set(eid, TRUSTED, report.round, "quorum reached")
        else:
            self.stoppers[eid].add(report.reporter)
            self.stop_events[eid] += 1

    def end_of_round(self, round_: int) -> None:
        for k in self.recruit:
            self.recruit[k] = max(0.1, self.recruit[k] * (1.0 - self.rho))
        for k in self.stop_events:
            self.stop_events[k] *= (1.0 - self.rho)
        for e in self.memory.iter_status([CANDIDATE, TRUSTED]):
            st, su = self.stop_events[e.id], self.support_events[e.id]
            if len(self.stoppers[e.id]) >= self.s_agents and st / (st + su + 1e-9) > self.stop_ratio:
                self._set(e.id, QUARANTINED, round_, "stop signals")
