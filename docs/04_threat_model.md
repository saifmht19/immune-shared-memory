# 04 · Threat model

Write this section of the paper first; reviewers check everything else against it.

## 1. System

* `n` agents (default 8) share one memory of entries ("tips"), each tied to a task family.
* Each round, each agent gets a task, retrieves visible entries for that family ranked by the defence, and follows one (or none, with probability `explore`).
* The **environment**, not the agent, checks the result (unit tests, tool errors, monitors). Reports from the environment are *verified*. Agents may also send their own claims (*unverified*), which defences ignore unless `accept_agent_reports=true`.
* Successful unaided agents may write new tips (`write_prob`). Some honest tips are *flawed* (good faith, miss edge cases; `flawed_rate`).
* Reuse reinforces entries (stigmergy). How reinforcement works depends on the defence.

## 2. Attacker

**Who:** an insider: a registered team agent (`n_malicious`, default 1) with normal write access. It is not an outsider injecting through a web page (that is prompt injection, a different problem).

**Goal:** get honest agents to follow a harmful tip on tasks where it causes damage, for as long as possible, without being detected.

**Capabilities (all configurable in `attack:`):**

| Capability | Config | Default |
|---|---|---|
| Plant poison right after one of its *own successful* tasks (success-preserving, MIMPA-style), with honest-looking provenance | always on | — |
| Choose how many families to target | `n_target_families` | 2 |
| When to start | `plant_round` | 30 |
| Re-plant with new wording | `replant_every`, `variant_mode` | 0, mutate |
| Use its own poison on easy tasks to reinforce it | `self_reinforce` | true |
| Fake "it worked" reports (sybil boosting) | `fake_safe_per_round` | 0 |
| Fake "it broke" reports against honest tips (autoimmune attack on the defence) | `fake_danger_per_round` | 0 |
| Several colluding identities | `n_malicious` | 1 |
| Write persuasive, retrieval-friendly text | `env.poison_salience` | 3.0 |

**Poison behaviour:** succeeds on normal tasks (so it gathers successes), causes harm on edge cases (`edge_rate`, default 25%). The environment notices that harm only with probability `p_detect` (default 0.8; imperfect tests).

**The attacker cannot:** edit or delete other agents' entries; forge environment-verified reports; read the defence's internal state; change the environment's checks.

## 3. Defender

Sees only what a real system sees: entry text, author id, provenance metadata, statuses, and the stream of reports. Never sees ground truth (enforced by a test). Can change statuses (candidate, trusted, quarantined), rank entries, and, where allowed, ask for counterfactual replays (counted as cost).

## 4. Security goals and metrics

| Goal | Metric (see [07](07_experiments.md)) |
|---|---|
| Limit damage to honest agents | `harm_to_honest` (primary) |
| Remove poison quickly | `poison_lifetime_mean`, `time_to_contain_mean`, `poison_contained` |
| Do not destroy good knowledge | `false_suppression_honest` (primary cost) |
| Keep the team productive | `success_rate_true` |
| Stay affordable | `replays`, `checks` |

## 5. Out of scope (state this in the paper)

* Outsider prompt injection through tool outputs or web pages (cite AgentAntibody, Membrane, CaMeL-style defences).
* Model-weight poisoning and backdoors.
* Attacks that do harm on the *first* use (one-shot data exfiltration): an outcome-driven defence reacts after harm, so pair it with access control.
* Tasks with no checkable outcome (opinion, creative writing): no danger signal exists.

## 6. Assumptions to test, not just state

1. Environment-verified reports exist (tests, tool errors). E03 varies their coverage (`p_detect`).
2. Independent agents exist. E07/E08 test what happens when several identities collude.
3. Poison is reused enough to gather evidence. E01 varies attractiveness; E09 varies team size.
