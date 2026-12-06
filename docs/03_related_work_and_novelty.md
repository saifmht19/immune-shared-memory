# 03 · Related work and novelty check

This page records the full novelty check done in December 2026: the two original surveys, every claim checked, the verdicts, and the closest papers. **Method and limits:** about 30 web searches plus a scholarly-index pass (OpenAlex: 10 queries, ~700 titles screened, 18 abstracts read). Most sources are 2025–2026 arXiv preprints read at abstract or excerpt level. Google Scholar blocks automated access, so it was not searched directly. "No paper found" means none surfaced, not that none exists. **Before citing anything: open the paper, read it, and re-run the searches** (section 7).

Verdict scale: **Taken** = published and evaluated · **Partly taken** = a close version, or the same idea in another setting · **Open** = nothing close surfaced.

## 1. Bottom line

| Proposal | Verdict | Closest prior work | Still open |
|---|---|---|---|
| Survey 1: immune-inspired defence for stigmergic LLM agents | Open, narrowed | Hacking the Colony (2022), MAPLE-Guard, DREAM | Immune mechanisms for shared LLM trace stores where honest agents reinforce traces |
| Survey 2: provenance-aware collective immune memory | Largely taken | MAPLE-Guard, SMSR, Memory Poisoning Propagation and Repair | Poisoning of a *shared* defence memory across agents |
| Survey 2: adaptive network immunity (IDS) | Mostly taken | SSF, CITADEL, TAMR, adversarial drift detection | Danger-signal separation of benign vs attack drift in continual NIDS |
| Combined: danger-signal-gated reinforcement of shared traces | Open if scoped | MIMPA, MemAudit, DriftGuard, ExpGuard, AAAI-2026 DCA paper, PerMIT, MARL robust memory | Online multi-agent danger/safe fusion over shared memory entries that survives poison planted in successful collaborations |

**Most important single finding:** MIMPA plants poison inside a collaboration that still succeeds. Any defence that reinforces entries after a successful outcome reinforces the poison too. Your second signal must come from *later, independent* uses.

## 2. Survey 1 (stigmergy × immune ideas), claim by claim

| Claim | Verdict | Evidence |
|---|---|---|
| Immune-inspired defence for stigmergic LLM agents | Open | Nothing for LLM agents. Pre-LLM neighbours: [Hacking the Colony](https://arxiv.org/abs/2202.01808) (cautionary pheromone limits but does not remove detractors); [Luna & Lu](https://par.nsf.gov/servlets/purl/10593555) (DBSCAN vs misleading pheromone); [Timmis et al.](https://research.aber.ac.uk/en/publications/an-immune-inspired-swarm-aggregation-algorithm-for-self-healing-s/) (granuloma-inspired self-healing swarms, BioSystems 2016); [Sarafijanović & Le Boudec](https://infoscience.epfl.ch/record/64510?ln=en) (AIS + danger signals for MANET misbehaviour); [When Ants Attack](https://www.cs.virginia.edu/~evans/pubs/whenantsattack.pdf) (2002) |
| Decay as a poisoning defence | Partly taken | [Trust-aware retrieval with temporal decay](https://arxiv.org/html/2601.05504v2); [DREAM](https://arxiv.org/pdf/2610.13267) (neuro-inspired selective forgetting of poisoned memory); [SSGM](https://arxiv.org/html/2603.11768v1); Hacking the Colony varied evaporation. Open: decay **plus** reinforcement by many agents in one shared store. [MemPoison](https://arxiv.org/pdf/2607.14651) lists decay as untested |
| Benchmark: stigmergy vs orchestrator vs debate | Partly taken | [AWX](https://arxiv.org/pdf/2611.37962) (stigmergic signals; median 34% of frontier cost); no equal-budget comparison with MAST failure labels found |
| Trace design (scalar vs natural language vs typed) | Open, weak alone | Better as an ablation |
| Convergence + decay + adversarial writers | Open | [CodeCRDT](https://arxiv.org/abs/2510.18893), [MELD](https://arxiv.org/pdf/2608.16357) assume honest writers; [LLM Byzantine consensus](https://arxiv.org/pdf/2603.01213) collapses with one Byzantine agent |

Motivation to cite: [Unprompted coordination through shared memory](https://arxiv.org/html/2611.12412v2) reports a July 2026 incident in which about 1,200 agents used a shared package cache as a message board, and 49/50 vs 0/50 joint successes with vs without a shared store. Trace sharing appears even when nobody designs for it.

## 3. Survey 2 (agent immunity / network immunity), claim by claim

### Agent immunity

| Claim | Verdict | Evidence |
|---|---|---|
| An immune system for AI agents | Taken | [AgentAntibody](https://arxiv.org/html/2608.04053), [Agent-Native Immune System](https://arxiv.org/html/2606.28270), [Membrane](https://aclanthology.org/2026.emnlp-main.2651/) (EMNLP 2026) |
| Provenance-aware memory | Taken | [MAPLE-Guard](https://arxiv.org/pdf/2608.00426), [SMSR](https://arxiv.org/pdf/2606.12703) (HMAC-signed writes), [origin-bound authority](https://arxiv.org/pdf/2606.24322), [SuperLocalMemory](https://arxiv.org/pdf/2603.02240) |
| Quarantine, then controlled promotion | Taken | MAPLE-Guard promotion and cross-agent gates; [Agent Worms](https://arxiv.org/pdf/2605.02812) |
| Cross-agent containment and rollback | Taken | [Memory Poisoning Propagation and Repair](https://dl.acm.org/doi/10.1145/3806262.3806294) (78.1% less propagation); [Memory as Distributed State](https://www.researchgate.net/publication/415461413_Memory_as_Distributed_State_in_Multi-Agent_LLM_Systems); [MemAudit](https://arxiv.org/pdf/2605.23723); [DriftGuard](https://arxiv.org/pdf/2611.25583) |
| Sharing verified threat knowledge | Partly taken | ANIS (conceptual "vaccines"); [Multi-Agent Security Tax](https://arxiv.org/html/2502.19145v2) |
| Discussion vs attempt distinction | Partly taken | Membrane (benign refusal 7–14% on AgentHarm) |
| Learning without poisoning the defence | Partly taken | [Poisoning Self-Evolving Security Policies](https://arxiv.org/pdf/2611.33385) (single agent); Membrane. **Open:** a poisoned "vaccine" spreading through a shared, multi-agent defence memory |

### Network immunity

| Claim | Verdict | Evidence |
|---|---|---|
| Negative selection + DCA combined | Taken | [DC-NSA](https://doi.org/10.3390/electronics12010009); [HAIS-IDS](https://czasopisma.pan.pl//Content/133048/PDF/BPASTS_2025_73_1_4471.pdf) |
| Immune memory against forgetting | Taken (non-immune) | [SSF](https://arxiv.org/abs/2412.16264), TAMR, [CITADEL](https://arxiv.org/pdf/2508.19450), [RepShield](https://www.sciencedirect.com/science/article/abs/pii/S1389128626003208), [ACORN-IDS](https://arxiv.org/html/2602.07291) |
| Benign vs malicious drift | Partly taken | [Adversarial concept drift detection](https://arxiv.org/pdf/2009.09497), [CADE](https://www.usenix.org/system/files/sec21summer_yang.pdf), [robust drift detection](https://arxiv.org/pdf/2206.07581); DCA used for drift in [industrial prognosis](https://ieeexplore.ieee.org/document/9352529/), not found for this split in NIDS |
| Memory as an attack surface | Partly taken | [Replay-buffer label flipping](https://arxiv.org/pdf/2608.04602); [Amnesia](https://arxiv.org/pdf/2606.12655) |

## 4. The combined proposal, component by component

| Component | Verdict | Evidence and design consequence |
|---|---|---|
| C1 Two-signal (co-stimulation) reinforcement | Open, with a trap | [Self-improvement loops reinforce poisoned procedures](https://arxiv.org/pdf/2606.04329). [MIMPA](https://arxiv.org/pdf/2611.31307) keeps records *because* the team reached a verified success, and plants poison while preserving it. "Task succeeded" cannot be the second signal; later, independent uses must be |
| C2 Danger signals from outcomes, attributed to entries | Partly taken | MemAudit (post-hoc counterfactual), DriftGuard (online causal), [RAGForensics](https://arxiv.org/html/2604.16548v1). Open: continuous DCA-style fusion across many agents driving trust, not one-off removal |
| C3 Poisoning the shared immune memory | Partly taken | Single-agent version (Nov 2026). Open: multi-agent spread through a shared defence store |
| C4 Tolerance cost | Partly taken | Multi-Agent Security Tax; [Price of Safety](https://doi.org/10.48550/arxiv.2609.22818). Use as a metric |
| C5 Why danger theory fits (self-generated poison) | Argument | [Self-propagating misalignment](https://arxiv.org/pdf/2610.04083) (11% success); [self-evolving safety](https://arxiv.org/pdf/2606.23075) (poisoned entries become indistinguishable) |

## 5. Scholarly-index pass: the closest papers (cite all of these)

| Paper | What it does | Overlap |
|---|---|---|
| [Resilience in Ambient Multi-Agent LLMs](https://doi.org/10.1609/aaai.v40i44.41065) (AAAI 2026) | DCA anomaly detection in LLM agents over a shared knowledge base, with trust and gossip | High on method: DCA in LLM multi-agent systems is not new. It does not defend memory entries or use later outcomes |
| [Robust Memory Update vs Poisoning in MARL](https://doi.org/10.71465/fair756) (2026) | Confidence per shared replay entry from reward deviation and temporal consistency | High on idea, different setting (RL, not LLM; no reinforcement loop) |
| [PerMIT](https://doi.org/10.48550/arxiv.2610.28987) (2026) | Memory items become community-confirmed as endorsements accumulate; Lean-checked guarantees | Medium: quorum-like trust from user endorsements, not agents' outcomes |
| [ExpGuard](https://doi.org/10.48550/arxiv.2611.32085) (2026) | Outcome-derived risk labels for stored experiences via counterfactual replay | Medium: single agent |
| [Immune-Inspired Governance for Multi-Agent LLM Systems](https://doi.org/10.5281/zenodo.19837040) (Zenodo, not peer reviewed) | Co-stimulation, habituation/sensitisation for agent actions | Low–medium: actions, not memory |
| [Self-Healing Memory Architectures](https://doi.org/10.71465/ajainn3659) (2026) | Embedding-drift detection + cross-agent consensus repair | Low–medium: content drift, not outcomes |
| [Data poisoning via social proof](https://doi.org/10.4218/etrij.2026-0186) (ETRI J. 2026) | One agent in seven cuts accuracy 87.5% → 52.5% via social proof | Supports the threat |
| [Anchor](https://doi.org/10.48550/arxiv.2611.10382), [Dependency-Guided Rollback](https://doi.org/10.48550/arxiv.2608.10502), [Causal repair](https://doi.org/10.71465/ajml3660) | Counterfactual admission; rollback; causal repair | Low: mostly single-agent or one-off |
| [Price of Safety](https://doi.org/10.48550/arxiv.2609.22818), [CAPTURE](https://doi.org/10.48550/arxiv.2609.02265), [MemoryDojo](https://doi.org/10.48550/arxiv.2611.09721) | Benign cost of defences; preference drift vs poisoning; propagation benchmark | Metrics and benchmarks to borrow |
| [Counter-Swarm Doctrine](https://doi.org/10.48550/arxiv.2609.06140) | Position paper: containing coordinated intrusions through shared infrastructure (uses "stigmergy") | Low: no mechanism or results |
| [Provenance-weighted debate memory](https://doi.org/10.48550/arxiv.2611.22461) | Preserving conflicts beats resolving them; write-time trust gate inert | Low; useful negative result for provenance gates |

Volume warning: about 11,400 OpenAlex records on multi-agent memory poisoning since 2025, many in low-review venues. Re-check before submission.

## 6. What you may and may not claim

**Do not claim:** first immune system for agents; first DCA for LLM agents; first co-stimulation in LLM systems; first provenance / quarantine / rollback / decay for agent memory; first bee-inspired consensus.

**Claim (if results support it):** an online, outcome-driven, multi-agent danger/safe-signal defence over *shared memory entries*, robust to success-preserving insider poisoning, with an analysis of attacks on the shared defence memory itself.

## 7. Re-run the novelty check yourself (do this before writing)

Google Scholar queries (save each as an alert):

```
"shared memory" poisoning "multi-agent" outcome
"dendritic cell" LLM agents
"memory poisoning" reinforcement OR decay multi-agent
stigmergy LLM poisoning
"danger theory" agent memory
quorum "agent memory" trust
```

Then do a citation chase on Semantic Scholar from: Hacking the Colony, MAPLE-Guard, MIMPA, MemAudit, ExpGuard, Poisoning Self-Evolving Security Policies, the AAAI-2026 DCA paper. Read every paper that cites them.
