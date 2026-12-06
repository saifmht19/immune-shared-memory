# 12 · Glossary and FAQ

## Glossary

| Term | Meaning here |
|---|---|
| Entry / tip / trace | One item in shared memory: advice for a task family |
| Shared memory | The store all agents read and write (`memory.py`) |
| Stigmergy | Coordination through traces in a shared environment; reuse reinforces traces |
| Reinforcement / pheromone (τ) | A number that grows when an entry is used successfully and evaporates over time |
| Poison | An attacker's harmful entry; works on normal tasks, harms on edge cases |
| Success-preserving poison | Poison planted right after a task that succeeded, so its provenance looks clean (MIMPA-style) |
| Edge case | A task instance with empty / malformed / boundary input, where poison does damage |
| `p_detect` | Probability the environment notices poison damage (test coverage) |
| Verified report | Outcome reported by the environment (tests, tool errors); cannot be forged |
| Unverified report | An agent's own claim; may be a lie |
| Danger theory | Immunology view: react to damage signals, not foreignness |
| DCA | Dendritic Cell Algorithm: fuses danger/safe/PAMP signals into mature/semi-mature contexts |
| PAMP | Pathogen-associated pattern; here, similarity to known-bad entries in immune memory |
| MCAV | Mature context antigen value: share of an entry's presentations made in a dangerous context |
| Co-stimulation | Two-signal rule: suppress only with cell evidence *and* independent damage witnesses |
| Tolerance | Not attacking healthy entries; here, a statistical test against the family's background failure rate |
| Autoimmunity | Wrongly suppressing honest entries |
| Inflammation | Signal amplification when a family's failure rate spikes |
| Immune memory | Stored signatures of suppressed entries; similar new entries are blocked |
| Quorum | Number of distinct independent supporters needed to trust an entry (bee-inspired) |
| Stop signal | A failure report that inhibits an entry (bee-inspired) |
| Candidate / trusted / quarantined | Entry statuses: visible-but-unproven / visible / hidden |
| Counterfactual replay | Re-running a task without an entry to see if the entry caused failure |
| Sybil | One attacker controlling several identities |
| False suppression | Share of honest entries quarantined |
| Cliff's delta | Effect size: P(X > Y) − P(X < Y); \|δ\| > 0.474 is large |

## FAQ

**Q: Is combining biology and computer science legitimate, or is it just a metaphor?**
Legitimate if the biology chooses the design and the experiments show it beats a non-biological version. Danger theory gives a specific rule (judge by damage, not origin) that explains why the defence catches insider poison that provenance checks miss. E05 tests whether the immune version beats a plain score. If it does not, drop the immune claim. See [02](02_background.md) §4.

**Q: Why not just use provenance or signatures?**
The poison is written by a real team member in a successful task: its provenance is clean. E02 shows `provenance` gives no protection.

**Q: Why not just audit every failure (causal replay)?**
It works on harm, but in the pilot it wrongly suppressed about half of honest tips (any flaky failure gets blamed) and needs one replay per failure, which grows linearly with team size (E09, E10).

**Q: Doesn't the defence react only after damage?**
Yes. That is a stated limitation. It limits *spread*. Pair it with access control for one-shot harms.

**Q: What if there are no tests or checkable outcomes?**
No danger signal, no defence. State this. Many agent tasks (coding, data pipelines, tool use) do produce checks.

**Q: Why is the simulation enough?**
It is not. It shows mechanisms and lets you run thousands of controlled trials. The paper needs Testbed B with real models.

**Q: The DCA is not better than the bee-quorum defence in the pilot. Is the project dead?**
No. The threat result stands; the DCA has the lowest false suppression with no replay cost; immune memory helps against re-planting; and the colluder results open a new contribution. See [13](13_roadmap_and_open_problems.md) for ways to improve the defence, and [10](10_paper_guide.md) for how to frame honest results.

**Q: How many seeds?**
30 per configuration for simulation; 5–10 for real-LLM runs (cost), with CIs.

**Q: Can I change the defaults?**
Yes, but tune on seeds 0–11 only and evaluate on 100+. Give baselines the same tuning budget.

**Q: Where are the numbers in the docs from?**
`results/` (pilot run). Re-running `immunemem run-all` reproduces them exactly on the same code version.
