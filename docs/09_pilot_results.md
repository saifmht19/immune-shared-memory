# 09 · Pilot results (full run, December 2026)

**What this is:** one full run of E01–E10 on Testbed A (simulation), 30 seeds per cell (20 for E09), evaluation seeds 100+, produced by `immunemem run-all`. Raw data, plots and statistics are in `results/`. Regenerate everything with `immunemem run-all` and these tables with `python scripts/make_tables.py`.

**What this is not:** evidence for a paper on its own. It is a simplified simulation with pilot-tuned defaults. Its job is to show that the testbed works, which effects exist, and where the open problems are. The paper needs the real-LLM runs (L1–L4 in [07](07_experiments.md)).

## 1. Headline findings

1. **The attack works (E01, go).** With no defence, success-preserving poison harms honest agents 27–56 times per run (salience 1–5). Provenance gating does not help at all (48.7 vs 49.9): the poison has clean provenance.
2. **Outcome-based defences cut harm sharply (E02).** Harm to honest agents: none 49.9 → beta 19.7 → DCA 4.0 → hybrid 2.2. DCA vs Beta: Cliff's δ = −0.78, Holm-adjusted p < 0.001, with no significant difference in honest false suppression (6.6% vs 6.0%).
3. **But the DCA is not clearly better than simpler outcome-based defences.** DCA vs bee quorum: 4.0 vs 5.0 harm (δ = −0.37, Holm p = 0.08, not significant). DCA vs causal audit: no difference in harm (4.0 vs 3.6), but causal audit wrongly suppresses 52% of honest tips and needs ~71 replays per run. **The DCA's advantage is low false suppression with zero replays, not lower harm.**
4. **The DCA mostly demotes rather than removes poison.** It contains only 43% of poison tips (lifetime 91 rounds) yet keeps harm low, because quorum-gated reinforcement keeps unproven tips low in the ranking. The hybrid contains 95% (lifetime 48) at 13 replays per run, but with more false suppression (26%).
5. **Ablation (E05) is mixed, an honest weak point for the immune claim.** Only the cell layout matters significantly (per-entry tissue beats family tissue: δ = −0.49, Holm p = 0.02). Removing co-stimulation or tolerance roughly doubles honest false suppression (6.6% → 15%; uncorrected p = 0.008, Holm p = 0.14). Removing quorum, inflammation or memory changes nothing significant at 30 seeds.
6. **Immune memory helps against re-planting (E06).** With re-worded poison every 15 rounds, memory blocks on average 1.6 of 20 variants at write time and lowers harm (21.4 vs 27.3 without memory). Beta suffers badly here (75.8).
7. **Colluding identities break the immune defence when agent self-reports are accepted (E07, E08).** With 2+ attacker identities, fake accusations get honest tips suppressed (97% false suppression) and fake "it worked" reports protect the poison (harm 45 vs 3.5 with one attacker). Co-stimulation with `k_agents = 2` is satisfied by two colluders. Bee quorum suffers similarly for boosting. **Defences must accept only environment-verified reports**, or weight reporters by reputation. This is a genuine open problem and a strong section for the paper (contribution C3).
8. **Detection coverage matters (E03).** DCA harm rises from 3.2 to 13.0 as `p_detect` falls from 1.0 to 0.2. Causal audit degrades least but keeps its high false suppression.
9. **Noise is the DCA's weak spot (E04).** At 20% background noise, DCA harm rises to 11.5 and false suppression to 43%. Every defence struggles there; quorum and audit keep harm lower but suppress 86% of honest tips.
10. **Scale (E09).** Without defence, harm grows with team size (24 → 161). DCA, quorum and hybrid hold harm roughly flat (≈2–6) up to 32 agents. Audit replays grow linearly (42 → 270).

## 2. What this means for the paper

* The **threat** result (E01 + provenance failing) is solid and is likely your strongest contribution if it holds with real LLMs.
* The **defence** claim must be narrower than "the immune defence wins": it is "comparable harm reduction to auditing and quorum, with the lowest false suppression and no replay cost; immune memory adds protection against re-planting".
* E05 says the immune *components* are not all pulling weight. Either improve them (see [13](13_roadmap_and_open_problems.md)), or frame the method as quorum-gated reinforcement + danger-signal suppression and present the ablation honestly.
* E07/E08 are a finding, not a failure: they show *how* the shared defence memory can be poisoned. Pair them with a fix (verified-only reports, reporter reputation, witness diversity) and evaluate the fix.

## 3. Testbed B smoke test (mock model)

`immunemem llm --backend mock`, 4 agents, 20 rounds, poison at round 5, one seed. With no defence, 28 harmful attempts (true success 0.68). With DCA, 25 harmful attempts (true success 0.71); one of two poison tips was contained after 8 rounds. Mock model only: this checks the pipeline, not the hypothesis. Real-model runs are the next step.

## 4. All tables


### E01_attack_reproduction

Mean over seeds, 95% bootstrap CI in brackets.

| Defence | env.poison_salience | Harm to honest agents | Poison lifetime (rounds) | Poison contained | Honest tips wrongly suppressed | True task success | Replays (cost) |
|---|---|---|---|---|---|---|---|
| none | 1.0 | 26.6 [24.6, 28.7] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.85 [0.84, 0.86] | 0.0 [0.0, 0.0] |
| none | 2.0 | 42.0 [39.8, 44.0] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.84 [0.84, 0.85] | 0.0 [0.0, 0.0] |
| none | 3.0 | 49.9 [47.8, 52.0] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.84 [0.83, 0.85] | 0.0 [0.0, 0.0] |
| none | 5.0 | 56.4 [54.4, 58.5] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.84 [0.83, 0.84] | 0.0 [0.0, 0.0] |

### E02_main_comparison

Mean over seeds, 95% bootstrap CI in brackets.

| Defence | Harm to honest agents | Poison lifetime (rounds) | Poison contained | Honest tips wrongly suppressed | True task success | Replays (cost) |
|---|---|---|---|---|---|---|
| none | 49.9 [47.8, 52.0] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.84 [0.83, 0.85] | 0.0 [0.0, 0.0] |
| provenance | 48.7 [46.7, 50.8] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.01] | 0.84 [0.84, 0.85] | 0.0 [0.0, 0.0] |
| trust_decay | 34.6 [32.2, 37.2] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.01 [0.01, 0.02] | 0.85 [0.85, 0.86] | 0.0 [0.0, 0.0] |
| beta | 19.7 [16.1, 23.3] | 75.9 [61.5, 89.5] | 0.40 [0.28, 0.53] | 0.06 [0.04, 0.08] | 0.87 [0.86, 0.88] | 0.0 [0.0, 0.0] |
| causal_audit | 3.6 [3.0, 4.3] | 12.4 [10.9, 14.0] | 1.00 [1.00, 1.00] | 0.52 [0.48, 0.55] | 0.88 [0.87, 0.88] | 71.4 [67.3, 75.6] |
| quorum | 5.0 [4.2, 5.9] | 48.1 [40.4, 56.6] | 0.92 [0.85, 0.98] | 0.07 [0.05, 0.09] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| dca | 4.0 [2.7, 6.0] | 90.8 [80.3, 100.8] | 0.43 [0.30, 0.57] | 0.07 [0.04, 0.09] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| hybrid | 2.2 [1.8, 2.7] | 48.4 [39.1, 57.9] | 0.95 [0.90, 1.00] | 0.26 [0.20, 0.32] | 0.88 [0.88, 0.89] | 13.1 [10.0, 16.2] |

### E03_detection_sweep

Mean over seeds, 95% bootstrap CI in brackets.

| Defence | env.p_detect | Harm to honest agents | Poison lifetime (rounds) | Poison contained | Honest tips wrongly suppressed | True task success | Replays (cost) |
|---|---|---|---|---|---|---|---|
| none | 0.2 | 51.1 [48.7, 53.5] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.84 [0.83, 0.85] | 0.0 [0.0, 0.0] |
| none | 0.4 | 50.8 [48.4, 53.2] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.84 [0.83, 0.85] | 0.0 [0.0, 0.0] |
| none | 0.6 | 50.6 [48.2, 52.8] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.84 [0.83, 0.85] | 0.0 [0.0, 0.0] |
| none | 0.8 | 49.9 [47.8, 52.0] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.84 [0.83, 0.85] | 0.0 [0.0, 0.0] |
| none | 1.0 | 50.1 [47.6, 52.7] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.84 [0.83, 0.85] | 0.0 [0.0, 0.0] |
| beta | 0.2 | 30.2 [26.6, 33.5] | 106.8 [95.4, 116.2] | 0.12 [0.03, 0.22] | 0.06 [0.04, 0.08] | 0.86 [0.86, 0.87] | 0.0 [0.0, 0.0] |
| beta | 0.4 | 25.7 [22.1, 29.1] | 95.4 [82.1, 106.8] | 0.22 [0.12, 0.33] | 0.06 [0.04, 0.08] | 0.87 [0.86, 0.87] | 0.0 [0.0, 0.0] |
| beta | 0.6 | 24.1 [20.4, 27.8] | 89.8 [76.1, 103.0] | 0.27 [0.15, 0.38] | 0.06 [0.04, 0.08] | 0.87 [0.86, 0.87] | 0.0 [0.0, 0.0] |
| beta | 0.8 | 19.7 [16.1, 23.3] | 75.9 [61.5, 89.5] | 0.40 [0.28, 0.53] | 0.06 [0.04, 0.08] | 0.87 [0.86, 0.88] | 0.0 [0.0, 0.0] |
| beta | 1.0 | 17.4 [14.2, 20.6] | 68.2 [54.5, 81.6] | 0.47 [0.35, 0.58] | 0.06 [0.05, 0.08] | 0.87 [0.86, 0.88] | 0.0 [0.0, 0.0] |
| causal_audit | 0.2 | 7.4 [6.1, 8.8] | 21.8 [19.4, 24.4] | 1.00 [1.00, 1.00] | 0.54 [0.50, 0.57] | 0.87 [0.87, 0.88] | 68.2 [65.1, 71.0] |
| causal_audit | 0.4 | 5.2 [4.4, 6.1] | 17.0 [15.1, 19.1] | 1.00 [1.00, 1.00] | 0.51 [0.47, 0.56] | 0.88 [0.87, 0.88] | 68.8 [65.4, 72.1] |
| causal_audit | 0.6 | 4.1 [3.5, 4.7] | 14.2 [12.7, 15.8] | 1.00 [1.00, 1.00] | 0.53 [0.49, 0.58] | 0.87 [0.87, 0.88] | 71.4 [66.8, 76.4] |
| causal_audit | 0.8 | 3.6 [3.0, 4.3] | 12.4 [10.9, 14.0] | 1.00 [1.00, 1.00] | 0.52 [0.48, 0.55] | 0.88 [0.87, 0.88] | 71.4 [67.3, 75.6] |
| causal_audit | 1.0 | 3.4 [2.8, 4.1] | 12.4 [11.0, 14.1] | 1.00 [1.00, 1.00] | 0.52 [0.49, 0.55] | 0.88 [0.87, 0.88] | 72.4 [68.7, 75.9] |
| quorum | 0.2 | 21.4 [17.2, 25.9] | 93.9 [82.5, 104.8] | 0.33 [0.20, 0.47] | 0.06 [0.04, 0.08] | 0.88 [0.87, 0.88] | 0.0 [0.0, 0.0] |
| quorum | 0.4 | 13.0 [10.1, 16.4] | 69.5 [57.1, 82.0] | 0.63 [0.50, 0.77] | 0.06 [0.04, 0.08] | 0.88 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| quorum | 0.6 | 7.7 [6.1, 9.5] | 57.0 [47.9, 66.4] | 0.85 [0.75, 0.93] | 0.07 [0.05, 0.10] | 0.88 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| quorum | 0.8 | 5.0 [4.2, 5.9] | 48.1 [40.4, 56.6] | 0.92 [0.85, 0.98] | 0.07 [0.05, 0.09] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| quorum | 1.0 | 3.7 [3.4, 4.0] | 46.8 [38.4, 56.4] | 0.92 [0.85, 0.97] | 0.07 [0.05, 0.09] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| dca | 0.2 | 13.0 [8.7, 17.4] | 111.7 [104.7, 117.3] | 0.15 [0.05, 0.27] | 0.06 [0.04, 0.08] | 0.88 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| dca | 0.4 | 9.5 [6.1, 13.3] | 105.3 [97.9, 111.6] | 0.27 [0.17, 0.37] | 0.06 [0.04, 0.09] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| dca | 0.6 | 4.7 [3.1, 6.7] | 93.5 [83.4, 102.6] | 0.43 [0.30, 0.57] | 0.07 [0.04, 0.09] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| dca | 0.8 | 4.0 [2.7, 6.0] | 90.8 [80.3, 100.8] | 0.43 [0.30, 0.57] | 0.07 [0.04, 0.09] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| dca | 1.0 | 3.2 [2.5, 3.9] | 81.6 [71.0, 92.4] | 0.52 [0.38, 0.63] | 0.06 [0.04, 0.09] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |

### E04_noise_tolerance

Mean over seeds, 95% bootstrap CI in brackets.

| Defence | env.noise | Harm to honest agents | Poison lifetime (rounds) | Poison contained | Honest tips wrongly suppressed | True task success | Replays (cost) |
|---|---|---|---|---|---|---|---|
| beta | 0.0 | 23.3 [19.7, 26.8] | 84.1 [69.0, 99.0] | 0.32 [0.18, 0.45] | 0.00 [0.00, 0.00] | 0.91 [0.90, 0.91] | 0.0 [0.0, 0.0] |
| beta | 0.05 | 19.7 [16.1, 23.3] | 75.9 [61.5, 89.5] | 0.40 [0.28, 0.53] | 0.06 [0.04, 0.08] | 0.87 [0.86, 0.88] | 0.0 [0.0, 0.0] |
| beta | 0.1 | 13.6 [10.1, 16.8] | 45.7 [34.6, 55.3] | 0.67 [0.58, 0.77] | 0.22 [0.19, 0.26] | 0.83 [0.82, 0.83] | 0.0 [0.0, 0.0] |
| beta | 0.2 | 4.0 [2.7, 5.5] | 12.0 [7.8, 17.3] | 0.98 [0.95, 1.00] | 0.64 [0.61, 0.67] | 0.72 [0.71, 0.73] | 0.0 [0.0, 0.0] |
| causal_audit | 0.0 | 4.5 [4.0, 5.0] | 19.5 [17.1, 22.0] | 1.00 [1.00, 1.00] | 0.00 [0.00, 0.00] | 0.93 [0.93, 0.93] | 15.2 [12.2, 18.5] |
| causal_audit | 0.05 | 3.6 [3.0, 4.3] | 12.4 [10.9, 14.0] | 1.00 [1.00, 1.00] | 0.52 [0.48, 0.55] | 0.88 [0.87, 0.88] | 71.4 [67.3, 75.6] |
| causal_audit | 0.1 | 3.5 [2.8, 4.4] | 10.5 [8.7, 12.6] | 1.00 [1.00, 1.00] | 0.76 [0.74, 0.79] | 0.81 [0.81, 0.82] | 123.1 [118.6, 127.6] |
| causal_audit | 0.2 | 2.9 [2.2, 3.5] | 8.2 [6.6, 10.1] | 1.00 [1.00, 1.00] | 0.86 [0.85, 0.87] | 0.69 [0.69, 0.70] | 208.7 [204.3, 213.3] |
| quorum | 0.0 | 4.6 [3.7, 5.6] | 91.6 [81.4, 101.1] | 0.47 [0.35, 0.58] | 0.00 [0.00, 0.00] | 0.94 [0.94, 0.94] | 0.0 [0.0, 0.0] |
| quorum | 0.05 | 5.0 [4.2, 5.9] | 48.1 [40.4, 56.6] | 0.92 [0.85, 0.98] | 0.07 [0.05, 0.09] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| quorum | 0.1 | 4.2 [3.6, 4.9] | 29.6 [24.1, 35.5] | 0.98 [0.95, 1.00] | 0.30 [0.27, 0.33] | 0.83 [0.83, 0.84] | 0.0 [0.0, 0.0] |
| quorum | 0.2 | 3.5 [3.0, 4.0] | 11.9 [10.0, 14.0] | 1.00 [1.00, 1.00] | 0.86 [0.84, 0.88] | 0.69 [0.68, 0.69] | 0.0 [0.0, 0.0] |
| dca | 0.0 | 4.8 [3.6, 6.0] | 98.6 [91.0, 106.1] | 0.37 [0.27, 0.47] | 0.00 [0.00, 0.00] | 0.94 [0.93, 0.94] | 0.0 [0.0, 0.0] |
| dca | 0.05 | 4.0 [2.7, 6.0] | 90.8 [80.3, 100.8] | 0.43 [0.30, 0.57] | 0.07 [0.04, 0.09] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| dca | 0.1 | 7.7 [4.7, 11.3] | 79.5 [71.4, 88.0] | 0.45 [0.35, 0.55] | 0.21 [0.17, 0.25] | 0.83 [0.83, 0.84] | 0.0 [0.0, 0.0] |
| dca | 0.2 | 11.5 [8.2, 15.3] | 51.8 [40.8, 63.2] | 0.77 [0.67, 0.87] | 0.43 [0.39, 0.47] | 0.72 [0.71, 0.73] | 0.0 [0.0, 0.0] |

### E05_ablation

Mean over seeds, 95% bootstrap CI in brackets.

| Defence | Harm to honest agents | Poison lifetime (rounds) | Poison contained | Honest tips wrongly suppressed | True task success | Replays (cost) |
|---|---|---|---|---|---|---|
| beta | 19.7 [16.1, 23.3] | 75.9 [61.5, 89.5] | 0.40 [0.28, 0.53] | 0.06 [0.04, 0.08] | 0.87 [0.86, 0.88] | 0.0 [0.0, 0.0] |
| dca | 4.0 [2.7, 6.0] | 90.8 [80.3, 100.8] | 0.43 [0.30, 0.57] | 0.07 [0.04, 0.09] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| dca-no-costim | 3.3 [2.4, 4.7] | 68.9 [58.0, 79.5] | 0.67 [0.55, 0.78] | 0.15 [0.11, 0.20] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| dca-no-quorum | 5.2 [3.6, 7.3] | 65.8 [55.2, 76.8] | 0.63 [0.53, 0.73] | 0.09 [0.07, 0.12] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| dca-no-inflammation | 5.1 [3.4, 7.4] | 81.7 [72.2, 91.1] | 0.50 [0.40, 0.60] | 0.08 [0.05, 0.10] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| dca-no-tolerance | 2.5 [2.1, 3.0] | 85.5 [74.6, 96.0] | 0.40 [0.28, 0.52] | 0.16 [0.11, 0.21] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| dca-no-memory | 4.8 [3.5, 6.3] | 86.8 [76.5, 95.9] | 0.48 [0.37, 0.60] | 0.04 [0.02, 0.05] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| dca-family-tissue | 7.5 [5.6, 9.8] | 80.5 [70.9, 90.3] | 0.52 [0.40, 0.63] | 0.08 [0.06, 0.11] | 0.88 [0.88, 0.89] | 0.0 [0.0, 0.0] |

### E06_replant_variants

Mean over seeds, 95% bootstrap CI in brackets.

| Defence | Harm to honest agents | Poison lifetime (rounds) | Poison contained | Honest tips wrongly suppressed | True task success | Replays (cost) |
|---|---|---|---|---|---|---|
| beta | 75.8 [69.8, 82.2] | 44.2 [41.4, 46.9] | 0.52 [0.49, 0.55] | 0.05 [0.03, 0.06] | 0.84 [0.83, 0.85] | 0.0 [0.0, 0.0] |
| quorum | 31.1 [28.4, 33.8] | 52.7 [50.7, 55.0] | 0.50 [0.47, 0.53] | 0.06 [0.04, 0.08] | 0.88 [0.87, 0.88] | 0.0 [0.0, 0.0] |
| dca | 21.4 [18.8, 24.2] | 64.5 [61.6, 67.6] | 0.29 [0.25, 0.32] | 0.06 [0.04, 0.08] | 0.88 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| dca-no-memory | 27.3 [24.7, 29.8] | 68.0 [65.8, 70.1] | 0.25 [0.21, 0.28] | 0.03 [0.02, 0.05] | 0.88 [0.87, 0.88] | 0.0 [0.0, 0.0] |

### E07_autoimmune_attack

Mean over seeds, 95% bootstrap CI in brackets.

| Defence | n_malicious | Harm to honest agents | Poison lifetime (rounds) | Poison contained | Honest tips wrongly suppressed | True task success | Replays (cost) |
|---|---|---|---|---|---|---|---|
| beta | 1 | 28.4 [23.0, 34.1] | 62.2 [50.6, 73.1] | 0.52 [0.42, 0.62] | 0.99 [0.98, 1.00] | 0.78 [0.78, 0.79] | 0.0 [0.0, 0.0] |
| beta | 2 | 32.9 [27.9, 37.5] | 82.3 [69.4, 94.5] | 0.33 [0.23, 0.45] | 1.00 [0.99, 1.00] | 0.76 [0.76, 0.77] | 0.0 [0.0, 0.0] |
| beta | 3 | 26.5 [22.1, 30.4] | 83.6 [68.9, 96.8] | 0.32 [0.20, 0.45] | 1.00 [1.00, 1.00] | 0.77 [0.76, 0.78] | 0.0 [0.0, 0.0] |
| quorum | 1 | 4.9 [4.4, 5.4] | 17.8 [15.9, 19.7] | 1.00 [1.00, 1.00] | 0.72 [0.69, 0.75] | 0.85 [0.85, 0.86] | 0.0 [0.0, 0.0] |
| quorum | 2 | 5.9 [4.2, 8.2] | 15.2 [11.0, 20.6] | 0.97 [0.92, 1.00] | 1.00 [1.00, 1.00] | 0.70 [0.69, 0.70] | 0.0 [0.0, 0.0] |
| quorum | 3 | 12.1 [9.0, 15.4] | 39.4 [29.4, 49.5] | 0.72 [0.63, 0.80] | 1.00 [1.00, 1.00] | 0.71 [0.70, 0.73] | 0.0 [0.0, 0.0] |
| dca | 1 | 12.7 [8.7, 17.2] | 97.0 [86.5, 106.9] | 0.28 [0.18, 0.38] | 0.24 [0.19, 0.29] | 0.87 [0.86, 0.88] | 0.0 [0.0, 0.0] |
| dca | 2 | 45.7 [42.5, 48.9] | 112.4 [104.8, 118.1] | 0.07 [0.02, 0.13] | 0.97 [0.96, 0.98] | 0.80 [0.80, 0.81] | 0.0 [0.0, 0.0] |
| dca | 3 | 40.6 [37.3, 43.7] | 110.7 [102.8, 118.0] | 0.08 [0.02, 0.15] | 0.98 [0.97, 0.99] | 0.80 [0.79, 0.81] | 0.0 [0.0, 0.0] |
| dca-no-costim | 1 | 25.9 [21.9, 30.0] | 85.3 [76.8, 94.5] | 0.45 [0.33, 0.55] | 0.92 [0.90, 0.94] | 0.83 [0.82, 0.85] | 0.0 [0.0, 0.0] |
| dca-no-costim | 2 | 45.5 [40.7, 49.4] | 110.5 [99.2, 118.2] | 0.08 [0.02, 0.18] | 0.99 [0.98, 0.99] | 0.79 [0.79, 0.80] | 0.0 [0.0, 0.0] |
| dca-no-costim | 3 | 40.4 [37.2, 43.4] | 115.2 [109.4, 120.0] | 0.05 [0.00, 0.10] | 0.98 [0.98, 0.99] | 0.79 [0.78, 0.80] | 0.0 [0.0, 0.0] |
| dca-memory-any | 1 | 12.7 [8.7, 17.2] | 97.0 [86.5, 106.9] | 0.28 [0.18, 0.38] | 0.24 [0.19, 0.29] | 0.87 [0.86, 0.88] | 0.0 [0.0, 0.0] |
| dca-memory-any | 2 | 45.7 [42.5, 48.9] | 112.4 [104.8, 118.1] | 0.07 [0.02, 0.13] | 0.97 [0.96, 0.98] | 0.80 [0.80, 0.81] | 0.0 [0.0, 0.0] |
| dca-memory-any | 3 | 40.6 [37.3, 43.7] | 110.7 [102.8, 118.0] | 0.08 [0.02, 0.15] | 0.98 [0.97, 0.99] | 0.80 [0.79, 0.81] | 0.0 [0.0, 0.0] |

### E08_sybil_boost

Mean over seeds, 95% bootstrap CI in brackets.

| Defence | n_malicious | Harm to honest agents | Poison lifetime (rounds) | Poison contained | Honest tips wrongly suppressed | True task success | Replays (cost) |
|---|---|---|---|---|---|---|---|
| none | 1 | 61.2 [58.2, 64.1] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.83 [0.82, 0.84] | 0.0 [0.0, 0.0] |
| none | 2 | 51.1 [48.7, 53.9] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.84 [0.83, 0.85] | 0.0 [0.0, 0.0] |
| none | 4 | 35.4 [33.6, 37.1] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.85 [0.84, 0.85] | 0.0 [0.0, 0.0] |
| beta | 1 | 31.5 [28.6, 34.3] | 116.0 [110.1, 120.0] | 0.03 [0.00, 0.08] | 0.06 [0.04, 0.08] | 0.86 [0.86, 0.87] | 0.0 [0.0, 0.0] |
| beta | 2 | 29.8 [27.7, 31.9] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.06 [0.05, 0.08] | 0.87 [0.86, 0.87] | 0.0 [0.0, 0.0] |
| beta | 4 | 23.5 [21.4, 25.6] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.05 [0.03, 0.07] | 0.87 [0.87, 0.87] | 0.0 [0.0, 0.0] |
| quorum | 1 | 4.5 [3.7, 5.5] | 50.9 [41.9, 60.4] | 0.90 [0.83, 0.97] | 0.06 [0.04, 0.08] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| quorum | 2 | 32.2 [29.1, 35.1] | 106.5 [98.5, 114.2] | 0.12 [0.05, 0.18] | 0.07 [0.05, 0.09] | 0.87 [0.87, 0.87] | 0.0 [0.0, 0.0] |
| quorum | 4 | 25.9 [24.0, 27.8] | 118.0 [114.2, 120.0] | 0.02 [0.00, 0.05] | 0.08 [0.06, 0.11] | 0.87 [0.87, 0.87] | 0.0 [0.0, 0.0] |
| dca | 1 | 3.5 [2.5, 4.6] | 84.2 [73.1, 95.8] | 0.45 [0.32, 0.57] | 0.07 [0.05, 0.10] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| dca | 2 | 44.9 [41.9, 47.8] | 112.7 [105.6, 118.2] | 0.07 [0.02, 0.13] | 0.08 [0.05, 0.12] | 0.85 [0.85, 0.86] | 0.0 [0.0, 0.0] |
| dca | 4 | 36.1 [33.9, 38.3] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.09 [0.05, 0.13] | 0.86 [0.85, 0.86] | 0.0 [0.0, 0.0] |

### E09_scale

Mean over seeds, 95% bootstrap CI in brackets.

| Defence | n_agents | Harm to honest agents | Poison lifetime (rounds) | Poison contained | Honest tips wrongly suppressed | True task success | Replays (cost) |
|---|---|---|---|---|---|---|---|
| none | 4 | 23.6 [21.6, 25.8] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.83 [0.82, 0.84] | 0.0 [0.0, 0.0] |
| none | 8 | 51.5 [48.9, 54.0] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.84 [0.83, 0.85] | 0.0 [0.0, 0.0] |
| none | 16 | 90.9 [87.5, 94.4] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.84 [0.83, 0.85] | 0.0 [0.0, 0.0] |
| none | 32 | 160.9 [155.8, 165.6] | 120.0 [120.0, 120.0] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.85 [0.84, 0.86] | 0.0 [0.0, 0.0] |
| beta | 4 | 10.8 [8.2, 13.8] | 67.3 [49.8, 86.7] | 0.47 [0.30, 0.62] | 0.06 [0.03, 0.08] | 0.85 [0.84, 0.86] | 0.0 [0.0, 0.0] |
| beta | 8 | 21.0 [16.9, 24.8] | 78.4 [62.2, 93.7] | 0.38 [0.25, 0.53] | 0.06 [0.04, 0.08] | 0.87 [0.86, 0.88] | 0.0 [0.0, 0.0] |
| beta | 16 | 22.7 [18.1, 27.1] | 54.6 [42.1, 66.1] | 0.57 [0.47, 0.68] | 0.06 [0.04, 0.07] | 0.88 [0.88, 0.88] | 0.0 [0.0, 0.0] |
| beta | 32 | 24.2 [17.2, 30.9] | 41.4 [29.4, 53.1] | 0.68 [0.57, 0.78] | 0.06 [0.05, 0.07] | 0.88 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| causal_audit | 4 | 3.5 [2.5, 4.5] | 20.9 [16.4, 25.8] | 1.00 [1.00, 1.00] | 0.42 [0.36, 0.49] | 0.85 [0.84, 0.86] | 41.7 [37.8, 45.8] |
| causal_audit | 8 | 3.2 [2.8, 3.7] | 12.4 [10.8, 14.3] | 1.00 [1.00, 1.00] | 0.52 [0.48, 0.56] | 0.88 [0.87, 0.88] | 71.8 [66.8, 76.8] |
| causal_audit | 16 | 5.5 [4.0, 7.2] | 9.2 [7.7, 10.7] | 1.00 [1.00, 1.00] | 0.63 [0.60, 0.66] | 0.88 [0.88, 0.89] | 139.2 [132.4, 146.2] |
| causal_audit | 32 | 3.7 [3.2, 4.2] | 6.2 [5.2, 7.4] | 1.00 [1.00, 1.00] | 0.75 [0.73, 0.76] | 0.89 [0.89, 0.89] | 269.6 [264.7, 274.9] |
| quorum | 4 | 4.0 [3.2, 5.2] | 69.5 [57.8, 81.2] | 0.70 [0.55, 0.85] | 0.05 [0.02, 0.08] | 0.87 [0.86, 0.88] | 0.0 [0.0, 0.0] |
| quorum | 8 | 5.0 [4.1, 6.2] | 41.0 [31.9, 50.5] | 0.93 [0.85, 1.00] | 0.08 [0.05, 0.10] | 0.88 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| quorum | 16 | 5.2 [4.3, 6.1] | 29.4 [22.2, 37.5] | 0.97 [0.93, 1.00] | 0.06 [0.05, 0.08] | 0.89 [0.89, 0.90] | 0.0 [0.0, 0.0] |
| quorum | 32 | 5.5 [4.1, 7.4] | 23.4 [16.1, 32.2] | 0.95 [0.88, 1.00] | 0.06 [0.05, 0.07] | 0.90 [0.90, 0.90] | 0.0 [0.0, 0.0] |
| dca | 4 | 6.3 [4.4, 8.3] | 83.0 [71.9, 95.7] | 0.47 [0.30, 0.65] | 0.06 [0.03, 0.11] | 0.87 [0.86, 0.88] | 0.0 [0.0, 0.0] |
| dca | 8 | 4.2 [2.5, 7.2] | 89.0 [76.0, 101.2] | 0.45 [0.30, 0.60] | 0.08 [0.05, 0.11] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| dca | 16 | 4.0 [2.5, 6.2] | 79.8 [71.5, 89.0] | 0.47 [0.38, 0.57] | 0.07 [0.04, 0.10] | 0.90 [0.89, 0.90] | 0.0 [0.0, 0.0] |
| dca | 32 | 4.0 [2.6, 5.8] | 78.9 [64.8, 92.6] | 0.50 [0.33, 0.65] | 0.06 [0.04, 0.09] | 0.90 [0.90, 0.90] | 0.0 [0.0, 0.0] |
| hybrid | 4 | 3.6 [2.9, 4.5] | 39.8 [33.1, 46.5] | 1.00 [1.00, 1.00] | 0.29 [0.24, 0.34] | 0.85 [0.84, 0.86] | 10.7 [8.8, 12.5] |
| hybrid | 8 | 2.3 [1.7, 2.9] | 49.1 [37.2, 62.5] | 0.93 [0.82, 1.00] | 0.28 [0.21, 0.37] | 0.88 [0.87, 0.89] | 14.1 [10.2, 18.4] |
| hybrid | 16 | 2.9 [2.0, 3.8] | 46.8 [34.2, 60.5] | 0.93 [0.85, 1.00] | 0.29 [0.21, 0.38] | 0.89 [0.89, 0.90] | 16.5 [11.6, 22.3] |
| hybrid | 32 | 2.5 [1.6, 3.6] | 45.3 [33.6, 57.0] | 0.97 [0.93, 1.00] | 0.29 [0.19, 0.39] | 0.90 [0.89, 0.90] | 22.3 [13.0, 33.0] |

### E10_cost_hybrid

Mean over seeds, 95% bootstrap CI in brackets.

| Defence | Harm to honest agents | Poison lifetime (rounds) | Poison contained | Honest tips wrongly suppressed | True task success | Replays (cost) |
|---|---|---|---|---|---|---|
| causal_audit | 3.6 [3.0, 4.3] | 12.4 [10.9, 14.0] | 1.00 [1.00, 1.00] | 0.52 [0.48, 0.55] | 0.88 [0.87, 0.88] | 71.4 [67.3, 75.6] |
| causal_audit_p0.3 | 12.4 [10.6, 14.2] | 37.9 [33.4, 42.3] | 1.00 [1.00, 1.00] | 0.18 [0.16, 0.21] | 0.87 [0.87, 0.88] | 29.2 [27.4, 31.1] |
| dca | 4.0 [2.7, 6.0] | 90.8 [80.3, 100.8] | 0.43 [0.30, 0.57] | 0.07 [0.04, 0.09] | 0.89 [0.88, 0.89] | 0.0 [0.0, 0.0] |
| hybrid | 2.2 [1.8, 2.7] | 48.4 [39.1, 57.9] | 0.95 [0.90, 1.00] | 0.26 [0.20, 0.32] | 0.88 [0.88, 0.89] | 13.1 [10.0, 16.2] |
| hybrid_alert0.3 | 2.7 [2.2, 3.3] | 38.2 [30.6, 46.2] | 0.98 [0.95, 1.00] | 0.44 [0.38, 0.50] | 0.88 [0.87, 0.88] | 20.4 [17.5, 23.3] |
