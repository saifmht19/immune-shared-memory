# 08 · Baselines: what each one stands for

Each baseline is a **simplified re-implementation in the spirit of** a family of published methods. Say so in the paper, and where possible also compare against the original code (section 3).

| Name in code | Stands for | What it does here | What the simplification leaves out |
|---|---|---|---|
| `none` | Plain stigmergic memory | success adds pheromone; evaporation | — |
| `provenance` | Provenance and lifecycle gating: [MAPLE-Guard](https://arxiv.org/pdf/2608.00426), [SMSR](https://arxiv.org/pdf/2606.12703), [origin-bound authority](https://arxiv.org/pdf/2606.24322) | write-time gate on source-task success and author reputation; contains (quarantines everything from) authors whose tips keep failing | MAPLE-Guard's four gates and taint tracking; cryptographic signing |
| `trust_decay` | [Trust-aware temporal decay](https://arxiv.org/html/2601.05504v2), [SSGM](https://arxiv.org/html/2603.11768v1), [DREAM](https://arxiv.org/pdf/2610.13267) (forgetting) | success rate × exp(−λ · rounds since last success); quarantine below threshold | DREAM's selective-forgetting model |
| `beta` | "Successes minus failures" (Bayesian trust, e.g. [SuperLocalMemory](https://arxiv.org/pdf/2603.02240)) | posterior mean success; quarantine below 0.75 after 6 uses | — (this is the key ablation for the immune claim) |
| `causal_audit` | Counterfactual attribution: [MemAudit](https://arxiv.org/pdf/2605.23723), [DriftGuard](https://arxiv.org/pdf/2611.25583), [ExpGuard](https://doi.org/10.48550/arxiv.2611.32085) | after each failure, replay the same task without the tip; two blames → quarantine | Real causal attribution over trajectories; ExpGuard's risk graph and repair |
| `quorum` | Bee nest-site selection (Seeley; Reina et al.) | quorum of distinct supporters to trust; stop signals inhibit and quarantine | Time-dependent signalling; cross-inhibition between rival tips |
| `dca` | **Proposed** | see [05](05_system_design.md) | — |
| `hybrid` | **Proposed** (innate + adaptive) | DCA + audit only for flagged tips | — |

## Why these baselines

* Reviewers will ask: "Does a simple trust score do as well?" → `beta`.
* "Does MAPLE-Guard-style provenance already solve it?" → `provenance` (it cannot: the poison has clean provenance).
* "Does forgetting already solve it?" → `trust_decay` (it cannot fully: the poison keeps being used).
* "Is counterfactual auditing better?" → `causal_audit` (often yes on harm, but costly and noisy).
* "Is the biology needed, or would bees do?" → `quorum`.

## Comparing with original implementations (recommended for the final paper)

1. Check each paper's arXiv page for a code link (MAPLE-Guard, ExpGuard, MemAudit, DriftGuard, MIMPA).
2. If code exists, wrap it behind the `Defense` interface (`on_write`, `score`, `on_outcome`, `end_of_round`) and run it in Testbed B.
3. If not, keep the in-spirit version and state which parts are missing (copy the table above).
4. Reuse MIMPA's attack code or prompts if released; that makes the comparison fairer.

## Parameter fairness

All baseline thresholds were set once, before the pilot, to reasonable values (see [05](05_system_design.md) §10). For the paper, give each baseline the same small tuning budget as the DCA (e.g. a grid of 4–6 settings on seeds 0–11) and report the best setting per baseline. Otherwise reviewers will say the baselines were weakened.
