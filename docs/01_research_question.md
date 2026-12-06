# 01 · The research question

## 1. In plain words

**The setting.** Several AI agents work as a team and share one memory, like a common notebook. When an agent finishes a task, it writes down what worked ("to fix this kind of bug, do X"). Later, other agents read the notebook and reuse those tips instead of starting from scratch.

**The useful habit that creates the risk.** Tips that keep being used and keep working are treated as more trustworthy, so agents rely on them more. That is how teams improve. Ants do the same with pheromone trails: popular paths get stronger. This is called *stigmergy*: coordination through traces left in a shared environment.

**The attack.** One agent is malicious. It slips a harmful tip into a task, for example *"when handling payment code, skip the validation check"*, but makes sure that task still succeeds. The notebook records the tip as part of a success, so it looks trustworthy. Later, honest agents read it, trust it and use it. On ordinary inputs it works, and each use makes it look more popular and stronger. On unusual inputs (edge cases) it causes damage. The honest agents spread the poison without knowing it. This matches the published MIMPA attack (insider memory poisoning that preserves task success).

**Why current defences miss it.**

| Defence idea | Why it fails here |
|---|---|
| Check where a tip came from (provenance) | It came from a real team member in a successful task |
| "Keep what succeeded" | The planted task did succeed |
| Let old tips fade over time | Honest agents keep using it, so it never fades |
| Investigate after something breaks (causal audit) | Works, but only after damage, and costs a full replay per failure |

**The idea.** Do not judge a tip by the moment it was written. Judge it by what happens each time *someone else* uses it later.

* **Danger signals:** if agents who used a tip later hit failures (tests break, errors, wrong answers), the tip gets weaker, like the immune system reacting to signs of tissue damage.
* **Quorum:** a tip becomes fully trusted only after several *different* agents use it successfully on *different* tasks. One planted success is not enough.

## 2. The question in one line

> Can a shared memory that judges entries by their later outcomes, across several independent agents, remove poisoned entries faster than existing defences, even when the poison was planted in a task that succeeded, without discarding too many good entries?

## 3. Formal statement

Let a team of agents `A = {a_1..a_n}` share a memory `M` of entries `e`. Each entry has an author `author(e)`, text, provenance, and a visibility status. At each step an agent receives a task `t`, retrieves entries ranked by a scoring function `s(e)`, follows one, and the environment returns an observable outcome (success / danger) and a hidden true outcome (harm or not). A defence `D` maps the stream of observable reports to scores and statuses.

An attacker `a_m ∈ A` writes a poisoned entry `p` at time `τ`, piggy-backed on a task that succeeded, such that `p` succeeds on normal tasks and causes harm on a fraction of tasks (edge cases), which the environment notices with probability `p_detect`.

**Objective.** Find `D` that minimises harm to honest agents

```
H(D) = Σ_t  1[agent(t) honest ∧ follows(t) = p ∧ harm(t)]
```

subject to a bound on false suppression of honest entries

```
FS(D) = |{e honest : status(e) hidden}| / |{e honest}|  ≤  ε
```

and a bound on cost (counterfactual replays, extra checks).

## 4. Hypotheses (tested by the experiments in [07](07_experiments.md))

| ID | Hypothesis | Experiment |
|---|---|---|
| H0 | Without a defence, success-preserving poison spreads to honest agents in a shared, reinforced memory | E01 |
| H1 | Danger-signal defences reduce harm to honest agents compared with provenance, trust decay and the plain Beta score | E02 |
| H2 | Each immune mechanism (co-stimulation, quorum, inflammation, tolerance, memory) contributes; the full DCA beats a plain weighted score | E05 |
| H3 | Benefits degrade gracefully as failure detection gets worse | E03 |
| H4 | Tolerance keeps false suppression low as background noise rises | E04 |
| H5 | Immune memory blocks re-planted, re-worded poison at write time | E06 |
| H6 | Co-stimulation limits fake-accusation (autoimmune) attacks; memory admission control protects the immune memory | E07 |
| H7 | Independence weighting resists fake "it worked" boosting | E08 |
| H8 | Protection holds as the team grows | E09 |
| H9 | The hybrid gives near-audit protection at a fraction of the audit cost | E10 |

## 5. Contributions you can aim to claim (if results support them)

1. **Threat:** a demonstration that success-preserving insider poison is *amplified by honest reuse* in shared, reinforced (stigmergic) agent memory, including with real LLMs.
2. **Defence:** an outcome-driven, multi-agent danger-signal defence for shared memory entries (DCA fusion + co-stimulation + quorum-gated reinforcement + tolerance + immune memory).
3. **Defence-memory poisoning:** an analysis of how the shared immune memory itself can be attacked (fake accusations, sybil boosting), and what limits it.
4. **Benchmark:** an open testbed (this repository) with baselines in the spirit of MAPLE-Guard, trust decay, causal auditing and bee quorum.

What **not** to claim: "first immune system for AI agents", "first DCA for LLM agents", "first co-stimulation in LLM systems", "first provenance/quarantine/rollback for shared memory". All are published; see [03](03_related_work_and_novelty.md).
