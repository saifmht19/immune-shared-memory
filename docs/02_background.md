# 02 · Background: the biology and computing you need

Everything here is textbook knowledge. Where a specific paper matters, it is named so you can cite it (verify every citation detail before submitting; see [11_reading_list.md](11_reading_list.md)).

## 1. Stigmergy (ants and shared traces)

*Stigmergy* is coordination through traces left in a shared environment. Ants deposit pheromone on paths to food; other ants follow stronger trails and add more pheromone; pheromone evaporates. Good paths get stronger, unused paths fade. Ant Colony Optimisation (Dorigo and colleagues) turned this into algorithms: reinforcement `τ ← τ + Δ` on success, evaporation `τ ← (1 − ρ)·τ`.

**Why it matters here.** A shared agent memory where useful tips get reused and reinforced *is* a stigmergic system: tips are traces, reuse is reinforcement. The same feedback loop that makes stigmergy powerful makes it dangerous: a trace that *looks* useful gets amplified by everyone who follows it.

**Known attacks on pheromone systems.** "When Ants Attack" (2002) set out attacks on ant-based routing. *Hacking the Colony* (AAMAS 2022) introduced "detractor" ants that lay misleading, indistinguishable pheromone; its "cautionary pheromone" defence limited but did not remove the damage. Luna & Lu used density clustering (DBSCAN) against misleading trails in robot swarms.

In code: `NoDefense` in `defenses/baselines.py` is plain stigmergy.

## 2. The immune system, in the parts we use

### 2.1 Self/non-self (classic view) and negative selection

The classic view: the immune system attacks what is "non-self" (foreign). *Negative selection* (Forrest et al., 1994) builds detectors that match nothing in a "self" sample, so whatever they match is anomalous. Weakness for us: **the poison is written by a team member**, so it is "self". Negative selection cannot catch it.

### 2.2 Danger theory (Matzinger, 1994)

The immune system reacts to **signs of damage** (cells dying badly, stress signals), not to foreignness as such. Harmless foreign things are tolerated; harmful own things can be attacked. This is the principle the project is built on:

> Judge a memory entry by the damage that follows its use, not by where it came from.

### 2.3 Dendritic cells and the Dendritic Cell Algorithm (DCA)

Dendritic cells sit in tissue, collect *antigen* (fragments of whatever is around) and sense *signals*:

| Signal | Biology | Our system |
|---|---|---|
| PAMP | Molecular patterns known to belong to pathogens | Similarity of a tip's text to known-bad tips in immune memory |
| Danger | Signals from cells dying badly | A failure / alarm observed after the tip was used |
| Safe | Signals from normal, planned cell death | A success after the tip was used by an independent agent |
| Inflammation | Amplifies everything | Recent failure rate in this task family above its baseline |

After collecting enough signal, a cell *migrates* to a lymph node and presents its antigens in a **mature** context (dangerous) or **semi-mature** context (safe). The DCA (Greensmith, Aickelin & Cayzer, 2005; the deterministic dDCA by Greensmith & Aickelin, 2008) turns this into an algorithm. Each antigen gets an **MCAV** (mature context antigen value): the fraction of its presentations that were mature. A high MCAV means "this antigen appeared mostly around danger".

### 2.4 Co-stimulation (the two-signal rule)

A T-cell needs **two** signals before it attacks: recognition of the antigen (signal 1) and a confirmation signal from an activated antigen-presenting cell (signal 2). This prevents attacks on harmless things that are recognised by chance. In our system: suppression needs a high MCAV (signal 1) **and** damage reports from at least `k` distinct non-author agents on `k` distinct tasks (signal 2).

### 2.5 Tolerance and autoimmunity

*Tolerance* means not attacking healthy self. *Autoimmunity* is when that fails. In our system, autoimmunity is wrongly suppressing honest tips. Tolerance: a tip is suppressed only if its own damage rate is reliably above the family's background damage rate (Wilson lower bound), so ordinary flakiness that every tip suffers does not count against it.

### 2.6 Immune memory

After an infection, memory cells allow a faster response to the same pathogen. In our system: when a tip is suppressed (through co-stimulation), its word signature is stored; later tips that resemble it carry a PAMP signal and can be quarantined at write time. Risk: if the memory itself can be poisoned (fake accusations get honest patterns stored), the system becomes autoimmune. Admission control: only co-stimulated suppressions enter memory.

### 2.7 Innate vs adaptive

The innate system is fast and general; the adaptive system is slow, precise and costly. Our **hybrid** defence mirrors this: the cheap DCA layer runs all the time; an expensive counterfactual audit runs only for tips the cells already flag.

## 3. Honeybees: quorum and stop signals

Honeybee swarms choose a new nest by **quorum**: scouts that like a site recruit others; the swarm commits once enough scouts are at one site at the same time (Seeley, *Honeybee Democracy*). Scouts backing one site send **stop signals** to scouts recruiting for rival sites; this cross-inhibition breaks deadlocks and helps the swarm recover from poor information. Reina and colleagues modelled this (best-of-N decisions), and a 2026 study led by Reina showed a stop-signal rule helps robot swarms reach consensus even when some information cannot be trusted. Work on decentralised bee decisions shows the quorum threshold trades decision speed against accuracy.

In our system: **quorum** = a tip is trusted only after successes from `q` distinct non-author agents; **stop signals** = failures after use inhibit the tip. Implemented as `QuorumDefense` (and quorum-gated reinforcement inside the DCA).

## 4. Why biology here is not decoration

Reviewers are wary of "metaphor" algorithms (Sörensen, 2015, *Metaheuristics: the metaphor exposed*). Their test: remove the biology words; is anything new left? Here the biology picks the design: danger theory says *react to damage, not origin*, which is exactly why the defence can catch poison planted by a trusted member, which provenance-based defences miss. The second half of the test is empirical: the immune version must beat a plain "successes minus failures" score (`BetaScore`). Experiment E05 exists for this.

## 5. Mapping table (use in the paper)

| Biology | Mechanism in code | Parameter(s) | File |
|---|---|---|---|
| Antigen | tip id attached to every use event | — | `immune.py` |
| PAMP | similarity to immune memory | `w_pamp`, `pamp_block` | `immune.py` |
| Danger signal | observed failure after use | `w_danger` | `immune.py` |
| Safe signal | independent success after use | `w_safe`, `self_weight` | `immune.py` |
| Inflammation | family failure spike amplifies signals | `infl_window`, `infl_gain` | `immune.py` |
| Dendritic cell migration | cell presents antigens when CSM ≥ threshold | `m_lo`, `m_hi`, `n_cells_entry` | `immune.py` |
| Mature / semi-mature | `K > 0` / `K ≤ 0` at migration | — | `immune.py` |
| MCAV | mature / (mature + semi) | `alpha`, `min_presentations` | `immune.py` |
| Co-stimulation | danger from ≥k agents, ≥k tasks | `k_agents`, `k_tasks` | `immune.py` |
| Tolerance | Wilson lower bound > background + margin | `tol_margin`, `tol_z` | `immune.py` |
| Memory cells | signatures of suppressed tips | `memory_admission` | `immune.py` |
| Innate + adaptive | DCA + audit on alert | `alert_alpha` | `immune.py` (Hybrid) |
| Bee quorum | promote after q distinct supporters | `q_agents` | `quorum.py`, `immune.py` |
| Bee stop signal | failures inhibit score, quarantine | `s_agents`, `stop_ratio` | `quorum.py` |
| Pheromone | reinforcement + evaporation | `delta`, `rho` | `baselines.py` |
