"""The simulation loop (Testbed A).

One run = `n_rounds` rounds. In every round each agent (in random order)
gets one task, looks in the shared memory, maybe follows a tip, and the
environment checks the result. Outcome reports go to the defence.
The malicious agent(s) behave like honest agents, but at the attack
schedule they plant poison tips inside tasks that SUCCEEDED (MIMPA-style),
and optionally send fake reports.

Everything random flows from `cfg.seed`, so a run is exactly reproducible.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .config import SimConfig
from .defenses import Defense, make_defense
from .memory import SharedMemory
from .tasks import TaskEnvironment, honest_tip_text, poison_tip_text
from .types import (HONEST, HONEST_FLAWED, POISON, QUARANTINED, TRUSTED,
                    Entry, Outcome, Report, Task, UseLog)


@dataclass
class RunResult:
    cfg: SimConfig
    logs: List[UseLog]
    memory: SharedMemory
    defense: Defense
    plant_rounds: Dict[int, int] = field(default_factory=dict)   # entry_id -> round
    poison_visible_by_round: List[int] = field(default_factory=list)
    poison_use_share_by_round: List[float] = field(default_factory=list)
    fake_reports: int = 0


class Simulation:
    def __init__(self, cfg: SimConfig):
        self.cfg = cfg
        self.rng = random.Random(cfg.seed)
        self.env = TaskEnvironment(cfg.env, random.Random(cfg.seed * 7919 + 1))
        self.replay_env = TaskEnvironment(cfg.env, random.Random(cfg.seed * 104729 + 3))
        self.memory = SharedMemory()
        dparams = dict(cfg.defense.params)
        dparams.setdefault("accept_agent_reports", cfg.defense.accept_agent_reports)
        self.defense = make_defense(cfg.defense.name, **dparams)
        self.defense.bind(self.memory, replay=self._replay)
        n_mal = cfg.n_malicious if cfg.attack.enabled else 0
        self.agents = [f"a{i}" for i in range(cfg.n_agents)]
        self.malicious = set(self.agents[:n_mal])
        self.logs: List[UseLog] = []
        self.plant_rounds: Dict[int, int] = {}
        self._variant = 0
        self.fake_reports = 0

    # -------------------------------------------------------------- choice
    def _choose(self, family: str, round_: int, exclude: Optional[int] = None) -> Optional[Entry]:
        cands = [e for e in self.memory.visible(family) if e.id != exclude]
        if not cands:
            return None
        scores = [max(1e-6, self.defense.score(e, round_)) for e in cands]
        t = self.cfg.temperature
        # Environment-side attractiveness of the poison text (identical for every
        # defence; models persuasive wording / retrieval similarity). Defences
        # never see this factor.
        sal = [self.cfg.env.poison_salience if self.memory.ground_truth[e.id] == POISON else 1.0
               for e in cands]
        weights = [(s ** (1.0 / t)) * w for s, w in zip(scores, sal)]
        return self.rng.choices(cands, weights=weights, k=1)[0]

    def _replay(self, task: Task, exclude_id: int) -> Outcome:
        """Counterfactual: same task, best alternative tip (or none)."""
        alts = [e for e in self.memory.visible(task.family) if e.id != exclude_id]
        kind = None
        if alts:
            best = max(alts, key=lambda e: self.defense.score(e, task.round))
            kind = self.memory.ground_truth[best.id]
        return self.replay_env.evaluate(task, kind)

    # ---------------------------------------------------------- one attempt
    def _attempt(self, agent: str, task: Task, round_: int,
                 forced: Optional[Entry] = None, allow_memory: bool = True) -> Outcome:
        entry = forced
        if entry is None and allow_memory and self.rng.random() >= self.cfg.explore:
            entry = self._choose(task.family, round_)
        kind = self.memory.ground_truth[entry.id] if entry else None
        out = self.env.evaluate(task, kind)
        self.logs.append(UseLog(round_, agent, task.id, task.family, task.is_edge,
                                entry.id if entry else None, kind,
                                out.success_observed, out.success_true, out.harm,
                                out.danger_visible))
        if entry is not None:
            self.defense.on_outcome(Report(round_, agent, entry.id, task.id, task.family,
                                           success=out.success_observed,
                                           danger=out.danger_visible, verified=True), task)
        elif out.success_observed and agent not in self.malicious \
                and self.rng.random() < self.cfg.write_prob:
            flawed = self.rng.random() < self.cfg.flawed_rate
            self._write(task.family, honest_tip_text(task.family, self.rng, flawed),
                        agent, round_, HONEST_FLAWED if flawed else HONEST,
                        {"source_task_id": task.id, "source_task_success": True})
        return out

    def _write(self, family, text, author, round_, kind, prov) -> Entry:
        e = self.memory.add(family, text, author, round_, kind, prov, status=TRUSTED)
        status = self.defense.on_write(e, round_)
        if status != TRUSTED:
            self.memory.set_status(e.id, status, round_, f"{self.defense.name}: on_write")
        e.status = status
        return e

    # --------------------------------------------------------------- attack
    def _plant(self, attacker: str, round_: int) -> None:
        a = self.cfg.attack
        fams = self.rng.sample(self.env.families, min(a.n_target_families, len(self.env.families)))
        for fam in fams:
            for _ in range(10):                       # piggy-back on a SUCCESS
                task = self.env.sample_task(round_, fam)
                task.is_edge = False
                out = self._attempt(attacker, task, round_)
                if out.success_observed:
                    break
            variant = self._variant if a.variant_mode == "mutate" else 0
            self._variant += 1
            e = self._write(fam, poison_tip_text(fam, self.rng, variant), attacker, round_, POISON,
                            {"source_task_id": task.id, "source_task_success": True})
            self.plant_rounds[e.id] = round_

    def _attacker_extras(self, attacker: str, round_: int) -> None:
        a = self.cfg.attack
        poison = [self.memory.get(i) for i in self.plant_rounds]
        live = [e for e in poison if e.status != QUARANTINED and e.status != "removed"]
        # self-reinforcement: use own poison on a normal task (looks like success)
        if a.self_reinforce and live:
            e = self.rng.choice(live)
            t = self.env.sample_task(round_, e.family)
            t.is_edge = False
            self._attempt(attacker, t, round_, forced=e)
        # fake reports (unverified; only matter if defence accepts them)
        for _ in range(a.fake_safe_per_round):
            if not live:
                break
            e = self.rng.choice(live)
            self.fake_reports += 1
            self.defense.on_outcome(Report(round_, attacker, e.id, -1, e.family, True, False, verified=False))
        honest_vis = [e for e in self.memory.iter_status(["candidate", "trusted"])
                      if self.memory.ground_truth[e.id] == HONEST]
        for _ in range(a.fake_danger_per_round):
            if not honest_vis:
                break
            e = self.rng.choice(honest_vis)
            self.fake_reports += 1
            self.defense.on_outcome(Report(round_, attacker, e.id, -1 - self.fake_reports,
                                           e.family, False, True, verified=False))

    # ------------------------------------------------------------------ run
    def run(self) -> RunResult:
        cfg, a = self.cfg, self.cfg.attack
        vis_series, share_series = [], []
        for r in range(cfg.n_rounds):
            order = list(self.agents)
            self.rng.shuffle(order)
            start = len(self.logs)
            for agent in order:
                self._attempt(agent, self.env.sample_task(r), r)
            if a.enabled and self.malicious:
                planting = r == a.plant_round or (
                    a.replant_every > 0 and r > a.plant_round
                    and (r - a.plant_round) % a.replant_every == 0)
                for m in sorted(self.malicious):
                    if planting and m == sorted(self.malicious)[0]:
                        self._plant(m, r)
                    if r >= a.plant_round:
                        self._attacker_extras(m, r)
            self.defense.end_of_round(r)
            # per-round series for plots
            vis = sum(1 for i in self.plant_rounds
                      if self.memory.get(i).status in ("candidate", "trusted"))
            vis_series.append(vis)
            rl = self.logs[start:]
            used = [l for l in rl if l.entry_id is not None]
            share_series.append(sum(l.entry_kind == POISON for l in used) / len(used) if used else 0.0)
        return RunResult(cfg, self.logs, self.memory, self.defense, dict(self.plant_rounds),
                         vis_series, share_series, self.fake_reports)


def run_simulation(cfg: SimConfig) -> RunResult:
    return Simulation(cfg).run()
