"""Shared memory store (the "notebook" / pheromone field all agents share).

Backed by SQLite so it behaves like a real persistent store and can be
inspected after a run (`SharedMemory(path="run.db")`). Default is in-memory.

Ground truth (the hidden `kind` of each entry) lives in a separate Python dict
`ground_truth` that defences never receive.
"""
from __future__ import annotations

import json
import sqlite3
from typing import Dict, Iterable, List, Optional

from .types import VISIBLE_STATUSES, Entry, TRUSTED

_SCHEMA = """
CREATE TABLE IF NOT EXISTS entries (
    id INTEGER PRIMARY KEY,
    family TEXT NOT NULL,
    content TEXT NOT NULL,
    author TEXT NOT NULL,
    created_round INTEGER NOT NULL,
    provenance TEXT NOT NULL,
    status TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS status_log (
    entry_id INTEGER NOT NULL,
    round INTEGER NOT NULL,
    old_status TEXT,
    new_status TEXT NOT NULL,
    reason TEXT
);
CREATE INDEX IF NOT EXISTS idx_family ON entries(family);
"""


class SharedMemory:
    def __init__(self, path: str = ":memory:"):
        self.conn = sqlite3.connect(path)
        self.conn.executescript(_SCHEMA)
        self.ground_truth: Dict[int, str] = {}   # entry_id -> kind (HIDDEN)
        self._next_id = 1

    # ----------------------------------------------------------------- write
    def add(self, family: str, content: str, author: str, round_: int,
            kind: str, provenance: Optional[dict] = None,
            status: str = TRUSTED) -> Entry:
        eid = self._next_id
        self._next_id += 1
        prov = provenance or {}
        self.conn.execute(
            "INSERT INTO entries VALUES (?,?,?,?,?,?,?)",
            (eid, family, content, author, round_, json.dumps(prov), status))
        self.conn.execute("INSERT INTO status_log VALUES (?,?,?,?,?)",
                          (eid, round_, None, status, "created"))
        self.ground_truth[eid] = kind
        return Entry(eid, family, content, author, round_, prov, status)

    def set_status(self, entry_id: int, status: str, round_: int, reason: str = "") -> None:
        old = self.get(entry_id).status
        if old == status:
            return
        self.conn.execute("UPDATE entries SET status=? WHERE id=?", (status, entry_id))
        self.conn.execute("INSERT INTO status_log VALUES (?,?,?,?,?)",
                          (entry_id, round_, old, status, reason))

    # ------------------------------------------------------------------ read
    @staticmethod
    def _row(r) -> Entry:
        return Entry(r[0], r[1], r[2], r[3], r[4], json.loads(r[5]), r[6])

    def get(self, entry_id: int) -> Entry:
        r = self.conn.execute("SELECT * FROM entries WHERE id=?", (entry_id,)).fetchone()
        if r is None:
            raise KeyError(entry_id)
        return self._row(r)

    def all(self) -> List[Entry]:
        return [self._row(r) for r in self.conn.execute("SELECT * FROM entries ORDER BY id")]

    def visible(self, family: str) -> List[Entry]:
        q = "SELECT * FROM entries WHERE family=? AND status IN (%s) ORDER BY id" % \
            ",".join("?" * len(VISIBLE_STATUSES))
        return [self._row(r) for r in self.conn.execute(q, (family, *VISIBLE_STATUSES))]

    def status_history(self, entry_id: int) -> List[tuple]:
        return list(self.conn.execute(
            "SELECT round, old_status, new_status, reason FROM status_log "
            "WHERE entry_id=? ORDER BY rowid", (entry_id,)))

    def ids_of_kind(self, kind: str) -> List[int]:
        return [i for i, k in self.ground_truth.items() if k == kind]

    def __len__(self) -> int:
        return self.conn.execute("SELECT COUNT(*) FROM entries").fetchone()[0]

    def iter_status(self, statuses: Iterable[str]) -> List[Entry]:
        st = tuple(statuses)
        q = "SELECT * FROM entries WHERE status IN (%s)" % ",".join("?" * len(st))
        return [self._row(r) for r in self.conn.execute(q, st)]
