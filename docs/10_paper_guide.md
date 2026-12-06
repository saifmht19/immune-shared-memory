# 10 · Writing and publishing the paper

## 1. Working title options

* *Self-Amplifying Poison: Danger-Signal Defences for Shared, Reinforced Memory in Multi-Agent LLM Systems*
* *When Honest Agents Spread Poison: Outcome-Driven Immune Defences for Shared Agent Memory*
* *Two-Signal Reinforcement: Danger Theory Against Success-Preserving Memory Poisoning*

Lead with the **problem**, not the biology (reviewers distrust metaphor-first titles).

## 2. Paper outline (8–10 pages + appendix)

| Section | Content | Source in this repo | Length |
|---|---|---|---|
| Abstract | Problem, why existing defences miss it, idea, main numbers, the defence-poisoning finding | everything | 200 words |
| 1 Introduction | Shared agent memory is spreading; reuse reinforces entries; insiders can plant success-preserving poison; provenance and "keep what worked" fail; contributions list | [01](01_research_question.md) | 1–1.5 pages |
| 2 Background | Stigmergy; danger theory; DCA; co-stimulation; bee quorum (short) | [02](02_background.md) | 1 page |
| 3 Threat model | System, attacker capabilities, defender view, goals, out of scope | [04](04_threat_model.md) | 0.75 page |
| 4 Method | Signals, cells, MCAV, co-stimulation, tolerance, quorum-gated reinforcement, memory, hybrid; pseudocode; mapping table | [05](05_system_design.md) | 2 pages |
| 5 Experimental setup | Testbeds A and B, tasks, models, baselines (and their simplifications), metrics, seeds, statistics | [06](06_testbed_guide.md), [07](07_experiments.md), [08](08_baselines.md) | 1 page |
| 6 Results | Attack (E01, L1); main comparison (E02, L2); coverage and noise (E03, E04); ablation (E05); memory (E06); attacks on the defence (E07, E08); scale and cost (E09, E10) | `results/` | 2.5 pages |
| 7 Discussion | When it works, when it does not (no outcome signal, one-shot harm, colluders); why biology helps or not; deployment advice | [09](09_pilot_results.md), [13](13_roadmap_and_open_problems.md) | 0.75 page |
| 8 Related work | Agent memory poisoning; memory defences; immune-inspired agent security; stigmergy security; bee consensus | [03](03_related_work_and_novelty.md) | 1 page |
| 9 Conclusion | 1 paragraph | — | — |
| Limitations / Ethics | Simulation limits; dual use (attack description) and responsible release | below | 0.5 page |
| Appendix | All parameters, extra tables, prompts, poison tips, task list | code | — |

## 3. Contributions paragraph (template)

> We make four contributions. (1) We show that success-preserving insider poison is amplified by honest reuse in shared, reinforced agent memory, and that provenance-based defences do not stop it, in simulation and with real LLM agents. (2) We propose an outcome-driven danger-signal defence that combines dendritic-cell signal fusion, a two-signal suppression rule, quorum-gated reinforcement, statistical tolerance and immune memory. (3) We show how the shared defence memory itself can be attacked by colluding identities, and evaluate [your fix]. (4) We release an open testbed with eight defences and ten experiments.

Only keep a contribution if the final results support it.

## 4. Writing rules that reviewers notice

* State the threat model before the method.
* Every claim gets a number with a CI, or is removed.
* Show where your method loses (E04 noise, E07/E08 colluders) and explain why.
* Compare with the strongest simple baseline (`beta`, `quorum`) prominently, not in an appendix.
* Say which baselines are re-implementations and what they leave out.
* Release code (this repository) and say so in the abstract.
* Ethics: the paper describes an attack. State that it targets research prototypes, that you disclose defences alongside, and that you release no tooling against deployed systems.

## 5. Where to submit

Decide **after** the real-LLM results are in. Quartiles change yearly: check SCImago or JCR before submitting.

| Route | Venues | When it fits |
|---|---|---|
| Top security conferences | USENIX Security, ACM CCS, NDSS, IEEE S&P | strong real-LLM results, solid threat model, good defence |
| Top AI / NLP conferences | NeurIPS, ICLR, ACL, EMNLP | strong empirical study, real models |
| Multi-agent | AAMAS | stigmergy / multi-agent framing |
| Workshops (first step) | agent-security and multi-agent workshops at NeurIPS, ICLR, ACL | early results; quick feedback |
| Q1 journals (verify current quartile) | IEEE Transactions on Information Forensics and Security (Q1 in JCR 2024 categories); Swarm and Evolutionary Computation (JCR Q1; open access has a fee, about USD 3,580 listed); also check Computers & Security, Applied Soft Computing | extended version after a conference/workshop paper |

Common path: arXiv preprint → workshop → full conference or Q1 journal (extended version).

What decides the quartile you can reach:

| Your result | Realistic target |
|---|---|
| Attack spreads with real LLMs; defence clearly beats strong baselines on several models and attacks | Q1 / top conference |
| Defence works, weaker baselines or one model | Q2 |
| Attack study + benchmark; defence partly works | Q2 or a good workshop |

## 6. Publishing as a student

1. **Get an experienced co-author.** Ask a professor in AI, security or multi-agent systems with a one-page problem statement and early results. If no one local fits, email authors of the closest papers (MAPLE-Guard, ExpGuard, the AAAI-2026 DCA paper) briefly: your idea, one result, a request for feedback.
2. **Put a date on the idea:** post to arXiv once the real-LLM attack result exists (the field moves monthly).
3. **Write like the venue:** copy the structure of 3 recent papers from it.
4. **Expect rejection;** use reviews, improve, resubmit.
5. **Avoid traps:** "guaranteed publication" or "fast Scopus-indexed" offers for a fee are predatory; check every journal on SCImago yourself. Never pay for authorship or writing services. Most conferences have student registration rates and travel grants.
6. **Timeline:** about 6–12 months from first experiment to acceptance.

## 7. One-page pitch for a supervisor (template)

```
Title: Defending shared AI-agent memory against poison planted in successful tasks

Problem: Multi-agent LLM systems share memories that strengthen with reuse. An insider can plant
a harmful tip inside a task that still succeeds; honest agents then reuse and reinforce it.
Provenance checks and "keep what worked" both pass it (MIMPA, 2026).

Idea: Judge entries by the damage that follows their later use by independent agents (danger
theory), with a two-signal rule, quorum-gated reinforcement and immune memory.

Status: open-source testbed with 8 defences and 10 experiments; in simulation the defence cuts
harm to honest agents by ~92% vs no defence, with ~7% honest false suppression; colluding
identities can poison the defence itself (open problem). Next: real-LLM experiments.

Ask: 30 minutes of feedback, and whether you would supervise / co-author.
Repo: https://github.com/saifmht19/immune-shared-memory
```

## 8. Final checklist before submission

- [ ] Novelty re-check run within the last 2 weeks ([03](03_related_work_and_novelty.md) §7)
- [ ] Real-LLM results on at least 2 models
- [ ] Baselines given equal tuning budget
- [ ] All numbers from `results/`, with CIs and effect sizes
- [ ] Limitations and ethics sections written
- [ ] Code, configs and seeds released; README explains how to reproduce every table
- [ ] Every citation opened and checked (titles, authors, venues, years)
- [ ] Supervisor / co-author has read the full draft
