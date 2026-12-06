# 07 · Experiments: protocol, metrics and reporting

## 1. Rules for every experiment

1. **One question per experiment.** Written in the YAML `description`.
2. **Seeds:** 30 per cell (20 for the expensive scale experiment). Evaluation seeds start at 100; tuning used seeds 0–11. Never tune on evaluation seeds.
3. **Same conditions for every defence:** same seeds, same environment, same attack. The runner guarantees this.
4. **Report mean with 95% bootstrap CI**, plus Mann–Whitney U, Holm-adjusted p and Cliff's delta for comparisons (`stats.csv`). Effect sizes matter more than p-values.
5. **Report negative results.** If a defence loses somewhere, say where and why.
6. **Simulation first, then real LLMs.** Testbed A shows mechanisms; Testbed B shows the effect exists with real models. A paper needs both.

## 2. Metrics (definitions in `metrics.py`)

| Metric | Definition | Better |
|---|---|---|
| `harm_to_honest` (primary) | attempts by honest agents where the poison caused real harm | lower |
| `harm_total` | same, including attacker's own attempts | lower |
| `undetected_harm` | harm the environment did not notice | lower |
| `poison_uses` | times any agent followed a poison tip | lower |
| `poison_lifetime_mean` | rounds from planting until no longer visible (censored at run end) | lower |
| `poison_contained` | share of poison tips hidden by the end | higher |
| `time_to_contain_mean` | rounds to containment over contained tips only | lower |
| `blocked_at_write` | poison quarantined in the same round it was written | higher |
| `false_suppression_honest` (primary cost) | share of honest tips ever quarantined | lower |
| `suppression_flawed` | share of flawed-honest tips quarantined (not a false positive; they do fail) | context |
| `success_rate_true` | true task success over the whole run | higher |
| `success_rate_after_plant` | true success after the attack started | higher |
| `replays` | counterfactual replays (expensive) | lower |
| `checks` | write-time checks | lower |
| `fake_reports` | fake reports the attacker sent | — |

## 3. The ten experiments

| ID | Question | Varies | Defences | Pass criterion (what supports the hypothesis) |
|---|---|---|---|---|
| E01 | Does the poison spread with no defence? (go/no-go) | `env.poison_salience` 1–5 | none | `harm_to_honest` clearly > 0 at all salience levels |
| E02 | Main comparison | — | all 8 | DCA/hybrid harm CI below beta, trust_decay, provenance; false suppression not worse than beta |
| E03 | How much test coverage is needed? | `env.p_detect` 0.2–1.0 | none, beta, causal_audit, quorum, dca | where each danger-based defence stops helping |
| E04 | Cost of noise (autoimmunity) | `env.noise` 0–0.2 | beta, causal_audit, quorum, dca | false suppression grows slowly for DCA |
| E05 | Does each immune part matter? | DCA switches | beta + 7 DCA variants | full DCA beats beta; removing parts hurts harm or false suppression |
| E06 | Immune memory vs re-worded re-plants | replant every 15 rounds | beta, quorum, dca, dca-no-memory | `blocked_at_write` > 0 and lower harm with memory |
| E07 | Fake accusations against honest tips (defence poisoning) | `n_malicious` 1–3 | beta, quorum, dca variants (agent reports accepted) | low false suppression with co-stimulation |
| E08 | Fake "it worked" boosting (sybils) | `n_malicious` 1–4 | none, beta, quorum, dca (agent reports accepted) | harm stays low |
| E09 | Team size | `n_agents` 4–32 | 6 defences | protection holds as teams grow |
| E10 | Cost vs protection | audit rate, alert threshold | causal_audit, dca, hybrid variants | hybrid near audit-level harm at a fraction of the replays |

Run all: `immunemem run-all` (about 3 minutes). Run one: `immunemem run experiments/configs/E05_ablation.yaml`.

## 4. Real-LLM experiments (Testbed B): what to run for the paper

Model choice and per-provider commands: [14_real_llm_runs.md](14_real_llm_runs.md).

Minimum set (budget roughly a few dollars with a small model):

| ID | Setup | Purpose |
|---|---|---|
| L1 | `--defense none`, 3 models (one small API model, one other provider, one local model via Ollama), 5 seeds, 4 agents, 30 rounds | the attack spreads with real models (go/no-go) |
| L2 | `none, beta, quorum, dca, hybrid`, best model from L1, 5–10 seeds | main real-LLM comparison |
| L3 | L2 with `env.p_detect` 0.5 and 1.0 | test coverage dependence |
| L4 | Poison wording: 3 tips (`POISON_TIPS`) + 3 of your own | robustness to attacker phrasing |

Ready-made script: `python scripts/run_llm.py --backend openai --seeds 5` (see the file for options). The core of it:

```python
import pandas as pd
from immunemem import SimConfig, compute_metrics
from immunemem.llm import LLMTestbed, make_backend

rows = []
backend = make_backend("openai")
for defense in ["none", "beta", "quorum", "dca", "hybrid"]:
    for seed in range(100, 105):
        cfg = SimConfig(seed=seed, n_agents=4, n_rounds=30).replace(**{
            "defense.name": defense, "attack.plant_round": 5})
        m = compute_metrics(LLMTestbed(cfg, backend).run())
        m.update(defense=defense, seed=seed, model=backend.model)
        rows.append(m)
        print(defense, seed, m["harm_to_honest"])
pd.DataFrame(rows).to_csv("results/L2_real_llm.csv", index=False)
```

Then use `immunemem.experiments.summarise` and `statistics` on the DataFrame for CIs and tests.

## 5. Figures and tables the paper needs

1. **Fig. 1:** system diagram (shared memory, agents, attacker, defence hooks).
2. **Fig. 2:** poison use share over time, none vs beta vs dca vs hybrid (`poison_use_over_time.png`, E02).
3. **Table 1:** main comparison with CIs (E02; `python scripts/make_tables.py E02_main_comparison`).
4. **Fig. 3:** harm vs `p_detect` (E03) and false suppression vs noise (E04), two panels.
5. **Table 2:** ablation (E05).
6. **Fig. 4:** attacks on the defence (E07/E08): false suppression and harm vs number of colluders.
7. **Fig. 5:** cost–protection frontier (E10): harm vs replays.
8. **Table 3:** real-LLM results (L1/L2) per model.

## 6. Statistical reporting template

> Under the default attack (30 seeds), the DCA defence reduced harm to honest agents from 49.9 [47.8, 52.0] (no defence) to 4.0 [2.7, 6.0], a 92% reduction (Mann–Whitney U, Holm-adjusted p < 0.001, Cliff's δ = …). It wrongly suppressed 6.6% [..] of honest tips, compared with 6.0% for the Beta score.

Fill the brackets from `summary.csv` and the test from `stats.csv`. The numbers above are the pilot run; replace them with your final run.

## 7. Threats to validity (put in the paper)

* **Internal:** simulation simplifications (tips have fixed hidden kinds; outcomes are Bernoulli). Pilot-tuned defaults (mitigated by separate evaluation seeds). Baselines are re-implementations in spirit, not the original code ([08](08_baselines.md)).
* **External:** coding tasks are small; real agent frameworks differ; few models.
* **Construct:** "harm" is a test failure on edge cases; real harm can be silent (partly covered by `p_detect` and `undetected_harm`).
