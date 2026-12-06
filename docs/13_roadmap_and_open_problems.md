# 13 · Roadmap and open problems

## 1. Next steps, in order

| # | Task | Done when | Time |
|---|---|---|---|
| 1 | Install, `pytest`, `immunemem quick`, read [05](05_system_design.md) with the code open | you can explain every line of `immune.py` | 2–3 days |
| 2 | Read MIMPA, MAPLE-Guard, ExpGuard (half a page each) | notes written | week 1 |
| 3 | **Go/no-go:** Testbed B with a real model, `--defense none`, 5 seeds | harm_to_honest clearly > 0 | week 2 |
| 4 | Re-run the novelty check ([03](03_related_work_and_novelty.md) §7); set Scholar alerts | no paper doing the same thing | week 2 |
| 5 | Fix the colluder problem (§2.1) and add it as a defence variant | E07/E08 false suppression and harm drop | weeks 3–4 |
| 6 | Real-LLM experiments L1–L4 ([07](07_experiments.md) §4) | tables with CIs | weeks 4–6 |
| 7 | Equal tuning budget for baselines; re-run E02, E05 | final tables | week 6 |
| 8 | Write the one-page pitch; contact a supervisor | meeting booked | week 3 (in parallel) |
| 9 | Draft paper ([10](10_paper_guide.md)) | full draft | weeks 7–9 |
| 10 | arXiv + workshop submission | submitted | week 10 |

## 2. Open problems (each can be a paper section)

### 2.1 Colluding identities (most important)

Two attacker identities satisfy `k_agents = 2` and poison the defence (E07, E08). Ideas to implement and test:

1. **Verified-only reports** (`accept_agent_reports=false`, already the default): show that this alone fixes E07/E08 when the environment is the only reporter.
2. **Reporter reputation:** weight each reporter's danger/safe signals by how often their past reports agreed with later verified outcomes.
3. **Witness diversity:** count witnesses from different trust domains (teams, models, providers), not just different ids.
4. **Danger requires verified evidence:** unverified danger can raise MCAV but never satisfy co-stimulation.

### 2.2 Make the immune parts earn their place

E05 shows quorum, inflammation and memory do not change harm significantly at 30 seeds. Ideas: per-family adaptive `w_danger` from the background failure rate (§3 of [05](05_system_design.md)); time-windowed MCAV (recent presentations weigh more); memory cells with affinity maturation (generalise from several suppressed variants); an appeal path that releases quarantined entries if later evidence clears them (reduces false suppression).

### 2.3 Faster containment without false suppression

The DCA demotes poison but rarely removes it quickly; the hybrid removes it but suppresses more honest tips. Try: audit only when co-stimulation is *almost* met; audit with two replays and require both to blame the entry.

### 2.4 Silent harm

When `p_detect` is low, there is little danger signal (E03). Ideas: delayed audits (sample past successes and re-check them with stronger tests); canary tasks (known edge cases injected periodically, like a vaccination).

### 2.5 Real frameworks

Port the defence hooks into a real multi-agent framework or a blackboard testbed such as Terrarium (see [06](06_testbed_guide.md) §7.4). Use real shared memories (vector store + metadata) and LLM retrieval instead of score-weighted choice.

### 2.6 Network-immunity spin-off (optional second paper)

The same danger/safe logic can separate benign from attack drift in continual intrusion detection: danger = confirmed incidents after adapting to new traffic; safe = no incidents. Baselines: SSF, CITADEL, TAMR. Data: UNSW-NB15, CIC-IDS-2017, Bot-IoT, ordered chronologically. No paper doing this surfaced in the novelty check.

## 3. Ideas considered and parked

| Idea | Why parked |
|---|---|
| Generic "immune system for AI agents" | Taken (AgentAntibody, ANIS, Membrane) |
| Provenance + quarantine + rollback | Taken (MAPLE-Guard, SMSR, repair papers) |
| New bee metaheuristic for binary optimisation ("hybrid bee quorum + distributed binary optimisation") | Crowded (binary ABC variants since 2012; adaptive hybrid binary ABC 2020); bee quorum reused here as a component instead |
| Stigmergy vs orchestrator benchmark alone | More empirical than conceptual; possible later paper |
