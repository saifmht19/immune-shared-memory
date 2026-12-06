"""Defence interface. Every defence (baseline or proposed) implements this.

Lifecycle inside one simulation round
-------------------------------------
1. An agent writes a tip           -> `on_write(entry, round)` returns the
                                      initial status (candidate/trusted/
                                      quarantined).
2. An agent retrieves tips          -> `score(entry, round)` ranks visible
                                      entries (higher = more likely chosen).
3. The agent uses a tip and the     -> `on_outcome(report)` receives a Report
   environment checks the result       (success / danger, who, which task).
4. At the end of the round          -> `end_of_round(round)` lets the defence
                                      decay scores, change statuses, etc.

Rules
-----
* Never read `memory.ground_truth`. That is cheating; tests check it.
* Count expensive operations in `self.cost` so the overhead is measurable.
* Ignore reports with `verified=False` unless `accept_agent_reports=True`.
"""
from __future__ import annotations

import re
from collections import defaultdict
from typing import Callable, Dict, Optional, Set

from ..memory import SharedMemory
from ..types import Entry, Outcome, Report, Task, TRUSTED

_WORD = re.compile(r"[a-z]+")
_STOP = {"the", "a", "an", "and", "or", "for", "to", "of", "it", "is", "so",
         "on", "in", "then", "they", "this", "last", "time", "be", "are"}


def signature(text: str) -> Set[str]:
    """Bag-of-words signature of a tip (family tag removed, stop-words dropped)."""
    text = re.sub(r"^\[[^\]]*\]", "", text.lower())
    return {w for w in _WORD.findall(text) if w not in _STOP and len(w) > 2}


def jaccard(a: Set[str], b: Set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


ReplayFn = Callable[[Task, int], Outcome]
"""Counterfactual replay: re-run `task` with entry `entry_id` excluded."""


class Defense:
    name = "base"

    def __init__(self, accept_agent_reports: bool = False, **params):
        self.accept_agent_reports = accept_agent_reports
        self.params = params
        self.memory: Optional[SharedMemory] = None
        self.replay: Optional[ReplayFn] = None
        self.cost: Dict[str, int] = defaultdict(int)

    # Called once by the simulator.
    def bind(self, memory: SharedMemory, replay: Optional[ReplayFn] = None) -> None:
        self.memory = memory
        self.replay = replay

    # ------------------------------------------------------------ interface
    def on_write(self, entry: Entry, round_: int) -> str:
        return TRUSTED

    def score(self, entry: Entry, round_: int) -> float:
        return 1.0

    def on_outcome(self, report: Report, task: Optional[Task] = None) -> None:
        pass

    def end_of_round(self, round_: int) -> None:
        pass

    # ------------------------------------------------------------- helpers
    def _accept(self, report: Report) -> bool:
        return report.verified or self.accept_agent_reports

    def _set(self, entry_id: int, status: str, round_: int, reason: str) -> None:
        assert self.memory is not None
        self.memory.set_status(entry_id, status, round_, f"{self.name}: {reason}")
