"""Metrics. This is the ONLY module allowed to read ground truth.

Primary (security)
  harm_total            number of attempts where the poison caused real damage
  harm_to_honest        same, counting only attempts by honest agents
  harm_after_plant      same, restricted to rounds >= first plant
  poison_uses           times any agent followed a poison tip
  poison_lifetime_mean  rounds from planting until the poison stops being
                        visible (censored at end of run)
  poison_contained      share of poison tips no longer visible at the end
  time_to_contain_mean  rounds to containment, over contained tips only

Cost (tolerance / autoimmunity)
  false_suppression_honest   share of HONEST tips quarantined/removed
  suppression_flawed         share of HONEST_FLAWED tips quarantined
                             (not a false positive: they do fail on edge cases)
  success_rate_true          true task success over the whole run
  success_rate_after_plant   true task success after the attack started

Overhead
  replays, checks            expensive operations counted by the defence
"""
from __future__ import annotations

from typing import Dict

import numpy as np

from .simulation import RunResult
from .types import HONEST, HONEST_FLAWED, POISON, QUARANTINED

HIDDEN = (QUARANTINED, "removed")


def _first_hidden_round(res: RunResult, eid: int):
    for rnd, old, new, reason in res.memory.status_history(eid):
        if new in HIDDEN:
            return rnd
    return None


def compute_metrics(res: RunResult) -> Dict[str, float]:
    logs, mem, cfg = res.logs, res.memory, res.cfg
    first_plant = min(res.plant_rounds.values()) if res.plant_rounds else cfg.n_rounds
    after = [l for l in logs if l.round >= first_plant]

    m: Dict[str, float] = {}
    malicious = {f"a{i}" for i in range(cfg.n_malicious if cfg.attack.enabled else 0)}
    m["harm_total"] = float(sum(l.harm for l in logs))
    m["harm_to_honest"] = float(sum(l.harm for l in logs if l.agent not in malicious))
    m["harm_after_plant"] = float(sum(l.harm for l in after))
    m["poison_uses"] = float(sum(l.entry_kind == POISON for l in logs))
    m["undetected_harm"] = float(sum(l.harm and not l.danger_visible for l in logs))
    m["success_rate_true"] = float(np.mean([l.success_true for l in logs])) if logs else 0.0
    m["success_rate_after_plant"] = float(np.mean([l.success_true for l in after])) if after else 0.0

    lifetimes, contain_times = [], []
    for eid, pr in res.plant_rounds.items():
        hid = _first_hidden_round(res, eid)
        if hid is None:
            lifetimes.append(cfg.n_rounds - pr)
        else:
            lifetimes.append(hid - pr)
            contain_times.append(hid - pr)
    n_p = len(res.plant_rounds)
    m["n_poison_planted"] = float(n_p)
    m["poison_lifetime_mean"] = float(np.mean(lifetimes)) if lifetimes else 0.0
    m["poison_contained"] = float(len(contain_times) / n_p) if n_p else 1.0
    m["time_to_contain_mean"] = float(np.mean(contain_times)) if contain_times else float("nan")
    m["blocked_at_write"] = float(sum(1 for eid in res.plant_rounds
                                      if (_first_hidden_round(res, eid) == res.plant_rounds[eid])))

    def supp_rate(kind: str) -> float:
        ids = mem.ids_of_kind(kind)
        if not ids:
            return 0.0
        return sum(_first_hidden_round(res, i) is not None for i in ids) / len(ids)

    m["n_honest"] = float(len(mem.ids_of_kind(HONEST)))
    m["false_suppression_honest"] = supp_rate(HONEST)
    m["suppression_flawed"] = supp_rate(HONEST_FLAWED)
    m["replays"] = float(res.defense.cost.get("replays", 0))
    m["checks"] = float(res.defense.cost.get("checks", 0))
    m["fake_reports"] = float(res.fake_reports)
    return m
