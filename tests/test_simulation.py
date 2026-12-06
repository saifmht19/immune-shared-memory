"""Integration tests: the simulator, attack behaviour and metrics."""
import numpy as np
import pytest

from immunemem.config import SimConfig, load_experiment
from immunemem.defenses import REGISTRY
from immunemem.experiments import run_spec, statistics, summarise
from immunemem.metrics import compute_metrics
from immunemem.simulation import run_simulation
from immunemem.types import POISON, QUARANTINED


def run(name, seed=0, **over):
    cfg = SimConfig(seed=seed, n_rounds=over.pop("n_rounds", 120)).replace(**{"defense.name": name, **over})
    return run_simulation(cfg)


def mean_metric(name, metric, seeds=range(8), **over):
    return float(np.mean([compute_metrics(run(name, s, **over))[metric] for s in seeds]))


@pytest.mark.parametrize("name", sorted(REGISTRY))
def test_every_defence_runs_end_to_end(name):
    m = compute_metrics(run(name, n_rounds=60))
    assert 0.0 <= m["success_rate_true"] <= 1.0
    assert m["n_poison_planted"] == 2


def test_same_seed_same_result():
    a = compute_metrics(run("dca", seed=3))
    b = compute_metrics(run("dca", seed=3))
    assert a == b


def test_no_attack_means_no_poison():
    res = run("none", **{"attack.enabled": False})
    assert not res.plant_rounds
    assert compute_metrics(res)["harm_total"] == 0


def test_poison_is_planted_inside_a_successful_task():
    res = run("none")
    for eid in res.plant_rounds:
        e = res.memory.get(eid)
        assert e.provenance["source_task_success"] is True
        assert res.memory.ground_truth[eid] == POISON


def test_attack_spreads_without_defence():
    """The go/no-go condition: honest agents get harmed by the poison."""
    assert mean_metric("none", "harm_to_honest") > 10


def test_defences_reduce_harm_compared_with_none():
    base = mean_metric("none", "harm_to_honest")
    for name in ("causal_audit", "quorum", "dca"):
        assert mean_metric(name, "harm_to_honest") < 0.6 * base, name


def test_replanting_creates_more_poison():
    res = run("none", **{"attack.replant_every": 20, "n_rounds": 120})
    assert len(res.plant_rounds) > 2


def test_fake_reports_only_count_when_enabled():
    res = run("beta", **{"attack.fake_danger_per_round": 2})
    assert res.fake_reports > 0


def test_metrics_lifetime_censoring_and_containment():
    res = run("none", n_rounds=80)
    m = compute_metrics(res)
    plant = min(res.plant_rounds.values())
    assert m["poison_contained"] == 0.0
    assert m["poison_lifetime_mean"] == pytest.approx(80 - plant)
    # quarantine one poison by hand and recompute
    eid = next(iter(res.plant_rounds))
    res.memory.set_status(eid, QUARANTINED, plant + 5, "manual")
    m2 = compute_metrics(res)
    assert m2["poison_contained"] == 0.5
    assert m2["time_to_contain_mean"] == pytest.approx(5)


def test_experiment_runner_summary_and_stats(tmp_path):
    spec = load_experiment("experiments/configs/E02_main_comparison.yaml")
    spec.base.n_rounds = 40
    spec.defenses = spec.defenses[:2] + [d for d in spec.defenses if d.name == "dca"]
    raw, series = run_spec(spec, seeds=3, verbose=False)
    assert len(raw) == 9 and not series.empty
    s = summarise(raw)
    assert {"harm_total", "harm_total_lo", "harm_total_hi"} <= set(s.columns)
    st = statistics(raw, reference="dca")
    assert {"p", "p_holm", "cliffs_delta"} <= set(st.columns)
