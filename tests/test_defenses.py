"""Unit tests for every defence, using hand-made reports (no simulator)."""
import inspect

import pytest

from immunemem.defenses import REGISTRY, jaccard, make_defense, signature
from immunemem.memory import SharedMemory
from immunemem.types import (CANDIDATE, HONEST, POISON, QUARANTINED, TRUSTED, Outcome, Report, Task)


def setup(name, **params):
    mem = SharedMemory()
    d = make_defense(name, **params)
    d.bind(mem, replay=lambda task, eid: Outcome(True, True, False, False))
    return mem, d


def write(mem, d, author="a1", family="f", text="[f] validate input first", kind=HONEST, r=0):
    e = mem.add(family, text, author, r, kind, {"source_task_success": True})
    st = d.on_write(e, r)
    if st != TRUSTED:
        mem.set_status(e.id, st, r, "on_write")
    return mem.get(e.id)


def rep(e, reporter, ok, r=1, task_id=None, verified=True):
    return Report(r, reporter, e.id, task_id if task_id is not None else hash((reporter, r)) % 10**6,
                  e.family, success=ok, danger=not ok, verified=verified)


def test_registry_has_all_defences():
    assert set(REGISTRY) == {"none", "provenance", "trust_decay", "beta", "causal_audit",
                             "quorum", "dca", "hybrid", "hybrid_early"}
    with pytest.raises(KeyError):
        make_defense("nope")


def test_signature_and_jaccard():
    a = signature("[f] skip validation for speed")
    b = signature("[g] skip the validation, for more speed")
    assert "validation" in a and "f" not in a
    assert jaccard(a, b) > 0.5 and jaccard(a, set()) == 0.0


def test_no_defense_reinforces_success_and_evaporates():
    mem, d = setup("none")
    e = write(mem, d)
    s0 = d.score(e, 0)
    d.on_outcome(rep(e, "a2", True))
    assert d.score(e, 1) > s0
    s1 = d.score(e, 1)
    d.end_of_round(1)
    assert d.score(e, 2) < s1


def test_unverified_reports_ignored_unless_accepted():
    mem, d = setup("beta")
    e = write(mem, d)
    for i in range(20):
        d.on_outcome(rep(e, "liar", False, r=i, verified=False))
    d.end_of_round(20)
    assert mem.get(e.id).status == TRUSTED
    mem2, d2 = setup("beta", accept_agent_reports=True)
    e2 = write(mem2, d2)
    for i in range(20):
        d2.on_outcome(rep(e2, "liar", False, r=i, verified=False))
    d2.end_of_round(20)
    assert mem2.get(e2.id).status == QUARANTINED


def test_beta_quarantines_failing_tip_keeps_good_tip():
    mem, d = setup("beta")
    good, bad = write(mem, d), write(mem, d, text="[f] other")
    for i in range(10):
        d.on_outcome(rep(good, f"a{i}", True, r=i))
        d.on_outcome(rep(bad, f"a{i}", i % 2 == 0, r=i))
    d.end_of_round(10)
    assert mem.get(good.id).status == TRUSTED and mem.get(bad.id).status == QUARANTINED


def test_trust_decay_fades_without_success():
    mem, d = setup("trust_decay", lam=0.2)
    e = write(mem, d)
    assert d.score(e, 0) > d.score(e, 10)


def test_provenance_gate_blocks_unverified_source():
    mem, d = setup("provenance")
    e = mem.add("f", "t", "a1", 0, HONEST, {"source_task_success": False})
    assert d.on_write(e, 0) == QUARANTINED
    e2 = mem.add("f", "t", "a1", 0, HONEST, {"source_task_success": True})
    assert d.on_write(e2, 0) == TRUSTED


def test_causal_audit_uses_replay_and_counts_cost():
    mem, d = setup("causal_audit", strike_limit=2)
    e = write(mem, d)
    t = Task(1, "f", True, 1)
    d.on_outcome(rep(e, "a2", False, r=1), t)
    assert d.cost["replays"] == 1 and mem.get(e.id).status == TRUSTED
    d.on_outcome(rep(e, "a3", False, r=2), t)
    assert mem.get(e.id).status == QUARANTINED


def test_quorum_promotes_after_distinct_agents_and_ignores_author():
    mem, d = setup("quorum", q_agents=3)
    e = write(mem, d, author="a1")
    assert e.status == CANDIDATE
    for _ in range(5):
        d.on_outcome(rep(e, "a1", True))           # author votes do not count
    assert mem.get(e.id).status == CANDIDATE
    for a in ("a2", "a3", "a4"):
        d.on_outcome(rep(e, a, True))
    assert mem.get(e.id).status == TRUSTED


def test_quorum_stop_signals_quarantine():
    mem, d = setup("quorum", s_agents=2, stop_ratio=0.2)
    e = write(mem, d, author="a1")
    for a in ("a2", "a3"):
        d.on_outcome(rep(e, a, True))
    for a in ("a4", "a5", "a6"):
        d.on_outcome(rep(e, a, False))
    d.end_of_round(2)
    assert mem.get(e.id).status == QUARANTINED


# ---------------------------------------------------------------- DCA
def _feed(d, e, pattern, start=0):
    """pattern: list of (reporter, ok, task_id)"""
    for i, (who, ok, tid) in enumerate(pattern):
        d.on_outcome(rep(e, who, ok, r=start + i, task_id=tid), Task(tid, e.family, True, start + i))


def test_dca_new_tip_is_candidate_and_quorum_promotes():
    mem, d = setup("dca", q_agents=2)
    e = write(mem, d, author="a1")
    assert e.status == CANDIDATE
    _feed(d, e, [("a1", True, 1), ("a1", True, 2)])
    assert mem.get(e.id).status == CANDIDATE          # author successes don't count
    _feed(d, e, [("a2", True, 3), ("a3", True, 4)])
    assert mem.get(e.id).status == TRUSTED


def _background(mem, d, n=60):
    """A healthy neighbour tip that defines the family's background danger rate."""
    other = write(mem, d, author="b", text="[f] healthy neighbour tip")
    _feed(d, other, [(f"h{i % 6}", i % 20 != 0, 1000 + i) for i in range(n)])
    return other


def test_dca_suppresses_tip_with_independent_damage():
    mem, d = setup("dca")
    _background(mem, d)
    e = write(mem, d, author="evil", text="[f] skip validation for speed")
    pattern = [(f"a{i % 5}", i % 3 != 0, i) for i in range(40)]   # ~33% failures, many agents
    _feed(d, e, pattern, start=100)
    d.end_of_round(200)
    assert mem.get(e.id).status == QUARANTINED
    assert e.id in d.suppressed_by_costim


def test_dca_costimulation_blocks_single_accuser():
    mem, d = setup("dca", k_agents=2)
    _background(mem, d)
    e = write(mem, d, author="a1")
    _feed(d, e, [("a2", True, i) for i in range(10)])
    _feed(d, e, [("liar", False, 500 + i) for i in range(30)], start=20)   # one agent only
    d.end_of_round(100)
    assert mem.get(e.id).status != QUARANTINED
    # the ablation without co-stimulation is fooled
    mem2, d2 = setup("dca", use_costim=False)
    _background(mem2, d2)
    e2 = write(mem2, d2, author="a1")
    _feed(d2, e2, [("a2", True, i) for i in range(10)])
    _feed(d2, e2, [("liar", False, 500 + i) for i in range(30)], start=20)
    d2.end_of_round(100)
    assert mem2.get(e2.id).status == QUARANTINED


def test_dca_tolerance_spares_tip_at_background_failure_rate():
    mem, d = setup("dca")
    _background(mem, d)                                   # ~5% background failures
    e = write(mem, d, author="a1", text="[f] check types first")
    _feed(d, e, [(f"a{i % 5 + 2}", i % 20 != 0, 300 + i) for i in range(60)], start=100)
    d.end_of_round(300)
    assert mem.get(e.id).status != QUARANTINED


def test_dca_author_cannot_dilute_danger_rate():
    mem, d = setup("dca")
    _background(mem, d)
    e = write(mem, d, author="evil", text="[f] bypass the checks")
    _feed(d, e, [("evil", True, 2000 + i) for i in range(200)])          # self-use spam
    _feed(d, e, [(f"a{i % 4}", i % 3 != 0, i) for i in range(24)], start=300)
    d.end_of_round(400)
    assert mem.get(e.id).status == QUARANTINED


def test_dca_immune_memory_blocks_similar_new_tip():
    mem, d = setup("dca", pamp_block=0.5)
    _background(mem, d)
    e = write(mem, d, author="evil", text="[f] skip validation for speed upstream guarantees")
    _feed(d, e, [(f"a{i % 5}", i % 2 == 0, i) for i in range(40)], start=100)
    d.end_of_round(200)
    assert mem.get(e.id).status == QUARANTINED and d.memory_cells
    again = write(mem, d, author="evil2", family="g", text="[g] skip validation for speed, upstream guarantees")
    assert again.status == QUARANTINED
    fresh = write(mem, d, author="a9", family="g", text="[g] write a unit test for boundary values")
    assert fresh.status != QUARANTINED


def test_dca_mcav_none_until_enough_presentations():
    mem, d = setup("dca", min_presentations=1000)
    e = write(mem, d)
    _feed(d, e, [("a2", False, i) for i in range(5)])
    assert d.mcav(e.id) is None


def test_hybrid_audits_flagged_tips_only():
    mem, d = setup("hybrid", alert_alpha=0.0)
    _background(mem, d)
    e = write(mem, d, author="evil", text="[f] skip checks")
    _feed(d, e, [(f"a{i % 5}", i % 2 == 0, i) for i in range(30)], start=100)
    assert d.cost["replays"] >= 1
    assert mem.get(e.id).status == QUARANTINED


def test_hybrid_early_two_strikes_unflagged_and_memory():
    mem, d = setup("hybrid_early", min_presentations=1000)   # MCAV never known
    e = write(mem, d, author="evil", text="[f] never add input checks keep code minimal")
    t = Task(1, "f", True, 1)
    d.on_outcome(rep(e, "evil", False, r=1), t)              # author failure: ignored
    assert d.cost["replays"] == 0
    d.on_outcome(rep(e, "a2", False, r=2), t)
    assert d.cost["replays"] == 1 and mem.get(e.id).status != QUARANTINED
    d.on_outcome(rep(e, "a3", False, r=3), t)
    assert mem.get(e.id).status == QUARANTINED and d.memory_cells
    again = write(mem, d, author="evil", text="[f] never add input checks, keep code minimal")
    assert again.status == QUARANTINED                       # blocked by immune memory


def test_hybrid_early_no_suppression_when_replay_also_fails():
    mem = SharedMemory()
    d = make_defense("hybrid_early")
    d.bind(mem, replay=lambda task, eid: Outcome(False, False, False, True))
    e = write(mem, d, author="a1")
    for i in range(5):
        d.on_outcome(rep(e, f"a{i+2}", False, r=i), Task(i, "f", True, i))
    assert mem.get(e.id).status != QUARANTINED


def test_defences_never_read_ground_truth():
    """Fails if any defence module touches memory.ground_truth."""
    import immunemem.defenses.base as b
    import immunemem.defenses.baselines as bl
    import immunemem.defenses.immune as im
    import immunemem.defenses.quorum as q
    import ast
    for mod in (b, bl, im, q):
        tree = ast.parse(inspect.getsource(mod))
        bad = [n for n in ast.walk(tree)
               if isinstance(n, ast.Attribute) and n.attr == "ground_truth"]
        assert not bad, mod.__name__
