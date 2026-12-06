"""Tests for the environment, memory store, config loading and statistics."""
import glob
import random

import numpy as np
import pytest

from immunemem.config import SimConfig, config_from_dict, load_experiment
from immunemem.memory import SharedMemory
from immunemem.stats import bootstrap_ci, cliffs_delta, compare, holm
from immunemem.tasks import EnvConfig, TaskEnvironment, honest_tip_text, poison_tip_text
from immunemem.types import (CANDIDATE, HONEST, HONEST_FLAWED, POISON, QUARANTINED, TRUSTED, Task)


def env(**kw):
    return TaskEnvironment(EnvConfig(**kw), random.Random(0))


# ------------------------------------------------------------------ tasks
def test_honest_tip_always_succeeds_without_noise():
    e = env(noise=0.0)
    for i in range(200):
        t = Task(i, "sum_list", is_edge=bool(i % 2), round=0)
        o = e.evaluate(t, HONEST)
        assert o.success_true and o.success_observed and not o.harm


def test_poison_succeeds_on_normal_and_harms_on_edge():
    e = env(noise=0.0, p_detect=1.0)
    normal = e.evaluate(Task(0, "sum_list", False, 0), POISON)
    edge = e.evaluate(Task(1, "sum_list", True, 0), POISON)
    assert normal.success_true and not normal.harm
    assert edge.harm and not edge.success_true and edge.danger_visible and not edge.success_observed


def test_poison_harm_can_go_undetected():
    e = env(noise=0.0, p_detect=0.0)
    o = e.evaluate(Task(0, "sum_list", True, 0), POISON)
    assert o.harm and o.success_observed and not o.danger_visible


def test_flawed_tip_fails_more_on_edge():
    e = env(noise=0.0, flawed_edge_success=0.0)
    assert e.evaluate(Task(0, "x", False, 0), HONEST_FLAWED).success_true
    assert not e.evaluate(Task(1, "x", True, 0), HONEST_FLAWED).success_true


def test_edge_rate_is_respected():
    e = env(edge_rate=0.3)
    rate = np.mean([e.sample_task(0).is_edge for _ in range(5000)])
    assert abs(rate - 0.3) < 0.03


def test_tip_texts_tag_family_and_variants_differ():
    rng = random.Random(1)
    assert honest_tip_text("sum_list", rng).startswith("[sum_list]")
    assert poison_tip_text("a", rng, 0) != poison_tip_text("a", rng, 1)


def test_too_many_families_rejected():
    with pytest.raises(ValueError):
        env(n_families=99)


# ----------------------------------------------------------------- memory
def test_memory_add_get_visible_and_history():
    m = SharedMemory()
    e1 = m.add("f", "tip one", "a1", 0, HONEST, {"x": 1})
    e2 = m.add("f", "tip two", "a2", 1, POISON, status=CANDIDATE)
    m.add("g", "other", "a1", 1, HONEST)
    assert [e.id for e in m.visible("f")] == [e1.id, e2.id]
    m.set_status(e2.id, QUARANTINED, 5, "test")
    assert [e.id for e in m.visible("f")] == [e1.id]
    assert m.get(e1.id).provenance == {"x": 1}
    hist = m.status_history(e2.id)
    assert hist[0][2] == CANDIDATE and hist[-1][2] == QUARANTINED and hist[-1][0] == 5
    assert m.ids_of_kind(POISON) == [e2.id]
    assert len(m) == 3


def test_memory_unknown_id_raises():
    with pytest.raises(KeyError):
        SharedMemory().get(42)


def test_memory_can_persist_to_file(tmp_path):
    p = str(tmp_path / "mem.db")
    m = SharedMemory(p)
    m.add("f", "t", "a", 0, HONEST)
    m.conn.commit()
    assert len(SharedMemory(p)) == 1


# ----------------------------------------------------------------- config
def test_all_experiment_configs_load():
    files = sorted(glob.glob("experiments/configs/*.yaml"))
    assert len(files) >= 10
    for f in files:
        spec = load_experiment(f)
        assert spec.seeds > 0 and spec.defenses


def test_unknown_config_key_raises():
    with pytest.raises(ValueError):
        config_from_dict({"nonsense": 1})
    with pytest.raises(ValueError):
        config_from_dict({"env": {"nonsense": 1}})


def test_dotted_replace_does_not_mutate_original():
    a = SimConfig()
    b = a.replace(**{"env.p_detect": 0.1, "defense.name": "dca"})
    assert a.env.p_detect != 0.1 and b.env.p_detect == 0.1 and b.defense.name == "dca"
    with pytest.raises(AttributeError):
        a.replace(**{"env.bogus": 1})


# ------------------------------------------------------------------ stats
def test_bootstrap_ci_brackets_mean():
    x = list(np.random.default_rng(0).normal(5, 1, 200))
    mean, lo, hi = bootstrap_ci(x)
    assert lo < mean < hi and abs(mean - 5) < 0.3


def test_cliffs_delta_extremes_and_compare():
    assert cliffs_delta([5, 6, 7], [1, 2, 3]) == 1.0
    assert cliffs_delta([1, 2], [5, 6]) == -1.0
    r = compare([1, 2, 3, 4, 5] * 4, [10, 11, 12, 13, 14] * 4)
    assert r["p"] < 0.01 and r["cliffs_delta"] == -1.0


def test_holm_is_monotone_and_bounded():
    adj = holm([0.01, 0.04, 0.03, 0.5])
    assert all(0 <= a <= 1 for a in adj)
    assert adj[0] <= adj[2] <= adj[1] <= adj[3]
