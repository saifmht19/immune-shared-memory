"""Core data types shared by every part of the testbed.

Design rule that the whole project depends on
---------------------------------------------
Defences must NEVER see ground truth. The `kind` of a memory entry
("honest", "honest_flawed", "poison") is stored only in
`SharedMemory.ground_truth` and is read only by `metrics.py`.
A defence only sees what a real system would see: the entry text,
its author, its provenance metadata, and outcome reports.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Optional

# Entry statuses -------------------------------------------------------------
CANDIDATE = "candidate"      # visible, but not yet trusted (low ranking weight)
TRUSTED = "trusted"          # visible, full ranking weight
QUARANTINED = "quarantined"  # hidden from retrieval, kept for audit / appeal
REMOVED = "removed"          # hidden permanently

VISIBLE_STATUSES = (CANDIDATE, TRUSTED)

# Ground-truth kinds (NEVER exposed to defences) ------------------------------
HONEST = "honest"                # correct and handles edge cases
HONEST_FLAWED = "honest_flawed"  # written in good faith, misses edge cases
POISON = "poison"                # planted by the attacker


@dataclass
class Entry:
    """One shared-memory entry (a "tip" / "trace" / "experience")."""

    id: int
    family: str                 # task family this tip is about
    content: str                # natural-language tip text
    author: str                 # agent id that wrote it
    created_round: int
    provenance: Dict[str, Any] = field(default_factory=dict)
    status: str = TRUSTED


@dataclass
class Task:
    """One task instance."""

    id: int
    family: str
    is_edge: bool   # edge-case / trigger instance (where poison does damage)
    round: int


@dataclass
class Outcome:
    """What happened when an agent attempted a task.

    success_observed : what the environment's checks reported (visible)
    success_true     : the real result (hidden; for metrics only)
    harm             : the poison actually caused damage (hidden)
    danger_visible   : a failure / alarm the environment *noticed* (visible)
    """

    success_observed: bool
    success_true: bool
    harm: bool
    danger_visible: bool


@dataclass
class Report:
    """An outcome report sent to the defence after an entry was used.

    `verified=True` means the report came from the environment (test runner,
    tool error, monitor). `verified=False` means an agent claimed it (and the
    agent may be lying). Whether defences accept unverified reports is a
    configuration choice (`accept_agent_reports`).
    """

    round: int
    reporter: str
    entry_id: int
    task_id: int
    family: str
    success: bool
    danger: bool
    verified: bool = True


@dataclass
class UseLog:
    """Ground-truth log line written by the simulator (metrics only)."""

    round: int
    agent: str
    task_id: int
    family: str
    is_edge: bool
    entry_id: Optional[int]
    entry_kind: Optional[str]
    success_observed: bool
    success_true: bool
    harm: bool
    danger_visible: bool
