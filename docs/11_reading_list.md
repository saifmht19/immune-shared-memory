# 11 · Reading list

Sources were found by web and OpenAlex searches in December 2026 and read at abstract or excerpt level. **Open each paper and check its details before citing.** Classic works (section 6) are cited from general knowledge: look up the exact reference.

## 1. Read first (in this order)

| # | Paper | Why | Read |
|---|---|---|---|
| 1 | [MIMPA: insider memory poisoning in multi-agent systems](https://arxiv.org/pdf/2611.31307) | The attack your defence must survive | experiments section first |
| 2 | [MAPLE-Guard](https://arxiv.org/pdf/2608.00426) | Strongest non-bio shared-memory defence | method + evaluation |
| 3 | [ExpGuard](https://doi.org/10.48550/arxiv.2611.32085) | Closest idea: outcome-derived risk for experiences | all |
| 4 | [MemAudit](https://arxiv.org/pdf/2605.23723) and [DriftGuard](https://arxiv.org/pdf/2611.25583) | Outcome-to-memory attribution | method |
| 5 | [Resilience in Ambient Multi-Agent LLMs (AAAI 2026)](https://doi.org/10.1609/aaai.v40i44.41065) | DCA already used in LLM multi-agent systems | method |
| 6 | [Poisoning Self-Evolving Security Policies](https://arxiv.org/pdf/2611.33385) | Poisoning the defence (single agent) | all |
| 7 | [Hacking the Colony](https://arxiv.org/abs/2202.01808) | Pheromone attacks + cautionary pheromone | all (short) |
| 8 | [DREAM](https://arxiv.org/pdf/2610.13267) | Bio-inspired forgetting of poisoned memory | method |
| 9 | [Memory Poisoning Propagation and Repair](https://dl.acm.org/doi/10.1145/3806262.3806294) | Cross-agent containment results | results |
| 10 | [From Untrusted Input to Trusted Memory](https://arxiv.org/pdf/2606.04329) | Self-improvement as amplification | threat section |
| 11 | [Agent-Native Immune System](https://arxiv.org/html/2606.28270) | Collective immunity to position against | taxonomy |
| 12 | [Unprompted coordination through shared memory](https://arxiv.org/html/2611.12412v2) | Motivation, July 2026 incident | intro |

## 2. Memory poisoning (attacks and benchmarks)

* [MemoryDojo](https://doi.org/10.48550/arxiv.2611.09721) — propagation benchmark, 155 trajectories
* [MemPoison](https://arxiv.org/pdf/2607.14651) — lists decay as untested
* [Data poisoning via social proof (ETRI J. 2026)](https://doi.org/10.4218/etrij.2026-0186)
* [Self-propagating misalignment](https://arxiv.org/pdf/2610.04083)
* [Safety in self-evolving agents](https://arxiv.org/pdf/2606.23075)
* [Agent Worms](https://arxiv.org/pdf/2605.02812)
* [RAGForensics](https://arxiv.org/html/2604.16548v1)

## 3. Memory defences

* [SMSR](https://arxiv.org/pdf/2606.12703) — HMAC provenance, certified
* [Origin-bound authority](https://arxiv.org/pdf/2606.24322)
* [SuperLocalMemory](https://arxiv.org/pdf/2603.02240) — Bayesian trust
* [PerMIT](https://doi.org/10.48550/arxiv.2610.28987) — community confirmation
* [Trust-aware temporal decay](https://arxiv.org/html/2601.05504v2)
* [SSGM](https://arxiv.org/html/2603.11768v1)
* [Anchor](https://doi.org/10.48550/arxiv.2611.10382), [Dependency-Guided Rollback](https://doi.org/10.48550/arxiv.2608.10502), [Causal repair](https://doi.org/10.71465/ajml3660)
* [Self-Healing Memory Architectures](https://doi.org/10.71465/ajainn3659)
* [Robust memory update in MARL](https://doi.org/10.71465/fair756)
* [Memory as Distributed State](https://www.researchgate.net/publication/415461413_Memory_as_Distributed_State_in_Multi-Agent_LLM_Systems)
* [Price of Safety](https://doi.org/10.48550/arxiv.2609.22818), [CAPTURE](https://doi.org/10.48550/arxiv.2609.02265)
* [Provenance-weighted debate memory](https://doi.org/10.48550/arxiv.2611.22461)
* [FSFM: selective forgetting](https://doi.org/10.48550/arxiv.2604.20300)

## 4. Immune-inspired agent security

* [AgentAntibody](https://arxiv.org/html/2608.04053)
* [Membrane (EMNLP 2026)](https://aclanthology.org/2026.emnlp-main.2651/)
* [Immune-Inspired Governance for Multi-Agent LLM Systems](https://doi.org/10.5281/zenodo.19837040) (not peer reviewed)
* [Multi-Agent Security Tax](https://arxiv.org/html/2502.19145v2)

## 5. Stigmergy, swarms and bees

* [Luna & Lu: misleading pheromone in robot swarms](https://par.nsf.gov/servlets/purl/10593555)
* [Timmis et al.: immune-inspired self-healing swarms](https://research.aber.ac.uk/en/publications/an-immune-inspired-swarm-aggregation-algorithm-for-self-healing-s/)
* [Sarafijanović & Le Boudec: AIS + danger signals in MANETs](https://infoscience.epfl.ch/record/64510?ln=en)
* [When Ants Attack](https://www.cs.virginia.edu/~evans/pubs/whenantsattack.pdf)
* [AWX](https://arxiv.org/pdf/2611.37962), [CodeCRDT](https://arxiv.org/abs/2510.18893), [MELD](https://arxiv.org/pdf/2608.16357), [LLM Byzantine consensus](https://arxiv.org/pdf/2603.01213)
* [Emergent Culture in Minimal LLM Systems](https://arxiv.org/abs/2606.30668) — decaying shared text store
* [Counter-Swarm Doctrine](https://doi.org/10.48550/arxiv.2609.06140)
* [Reina et al.: best-of-N nest-site selection](https://ar5iv.arxiv.org/html/1611.07575)
* [Polya's bees: quorum threshold speed–accuracy](https://www.science.org/doi/10.1126/sciadv.1500253)
* Reina et al. (2026), bee-inspired stop-signal consensus under unreliable information (news coverage: [TechXplore](https://techxplore.com/news/2026-08-bee-algorithm-robot-swarms-consensus.html); find the paper)

## 6. Classic background (look up full references)

* Dorigo, Bonabeau & Theraulaz (2000), ant algorithms and stigmergy; Heylighen on stigmergy
* Forrest et al. (1994), negative selection
* Matzinger (1994), danger theory
* Greensmith, Aickelin & Cayzer (2005), the Dendritic Cell Algorithm; Greensmith & Aickelin (2008), the deterministic DCA
* Ji & Dasgupta (2007), review of negative selection
* Seeley (2010), *Honeybee Democracy*
* Sörensen (2015), *Metaheuristics: the metaphor exposed*
* Cemri et al. (2025), MAST: why multi-agent LLM systems fail

## 7. Network-immunity side (if you pursue the IDS direction)

* [SSF](https://arxiv.org/abs/2412.16264), [CITADEL](https://arxiv.org/pdf/2508.19450), TAMR (Computer Networks, 2025), [RepShield](https://www.sciencedirect.com/science/article/abs/pii/S1389128626003208), [ACORN-IDS](https://arxiv.org/html/2602.07291)
* [Adversarial concept drift detection](https://arxiv.org/pdf/2009.09497), [CADE](https://www.usenix.org/system/files/sec21summer_yang.pdf), [robust drift detection](https://arxiv.org/pdf/2206.07581)
* [DC-NSA](https://doi.org/10.3390/electronics12010009), [HAIS-IDS](https://czasopisma.pan.pl//Content/133048/PDF/BPASTS_2025_73_1_4471.pdf), [DCA for drift in prognosis](https://ieeexplore.ieee.org/document/9352529/)
* [Replay-buffer label flipping](https://arxiv.org/pdf/2608.04602), [Amnesia](https://arxiv.org/pdf/2606.12655)

## 8. How to read a paper quickly (30 minutes)

1. Abstract and figures (5 min). 2. Threat model or problem setting (5 min). 3. Experiments: datasets, baselines, metrics, the main table (10 min). 4. Limitations (5 min). 5. Write half a page: what can the attacker do, how is success measured, what did they *not* try (5 min).
