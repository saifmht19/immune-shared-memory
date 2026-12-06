# 00 · Start here

This is the entry point. Read this page first, then follow the reading order below. Every other document is linked from here.

## What this project is

A research project on one specific security problem:

> When several AI agents share a memory that gets stronger the more it is used, an insider can plant a harmful entry inside a task that still succeeds. Honest agents then spread it. Can an immune-inspired defence, which judges entries by the damage that follows their later use, remove such entries faster than existing defences, without throwing away too many good ones?

The repository contains the question, the novelty analysis, two testbeds, eight defences, ten experiments, tests, pilot results and a paper-writing guide.

## Reading order

| Step | Document | Why | Time |
|---|---|---|---|
| 1 | [01_research_question.md](01_research_question.md) | The problem in plain words, then formally | 20 min |
| 2 | [02_background.md](02_background.md) | Stigmergy, immune systems, danger theory, bees: the biology you need | 45 min |
| 3 | [04_threat_model.md](04_threat_model.md) | What the attacker can and cannot do | 20 min |
| 4 | [05_system_design.md](05_system_design.md) | How the defence works, every formula | 60 min |
| 5 | [06_testbed_guide.md](06_testbed_guide.md) | Install, run, change things | 30 min + hands-on |
| 6 | [07_experiments.md](07_experiments.md) | The 10 experiments and how to report them | 40 min |
| 7 | [09_pilot_results.md](09_pilot_results.md) | What the first full run showed | 20 min |
| 8 | [03_related_work_and_novelty.md](03_related_work_and_novelty.md) | What is already published; what you may claim | 45 min |
| 9 | [08_baselines.md](08_baselines.md) | How each baseline maps to published work | 20 min |
| 10 | [13_roadmap_and_open_problems.md](13_roadmap_and_open_problems.md) | What to do next, in order | 20 min |
| 11 | [10_paper_guide.md](10_paper_guide.md) | Writing, venues, publishing as a student | 40 min |
| 12 | [14_real_llm_runs.md](14_real_llm_runs.md) | Which models to test and exact commands | 15 min |
| 13 | [15_failure_log.md](15_failure_log.md) | Every error, failure and negative result so far, with fixes | 10 min |
| Any time | [11_reading_list.md](11_reading_list.md), [12_glossary_faq.md](12_glossary_faq.md) | Papers to read; definitions | as needed |

## The five-step plan (from the project discussion)

Do one step at a time. Do not look ahead.

**Step 1 · Read three papers (week 1).** MIMPA (the attack to beat), MAPLE-Guard (strongest non-bio defence), ExpGuard (closest idea). For each, write half a page: what the attacker can do, how success is measured, what they did *not* try. Links: [11_reading_list.md](11_reading_list.md).

**Step 2 · Set up your tools (week 1, in parallel).** Python, a virtual environment, this repository, the tests passing. Optional: an LLM API key or Ollama. See [06_testbed_guide.md](06_testbed_guide.md).

**Step 3 · Run the smallest team (week 2).** Run Testbed A (`immunemem quick`) and Testbed B with the mock model (`immunemem llm --backend mock`). Read the code paths in [05_system_design.md](05_system_design.md).

**Step 4 · Attack it (week 3). Go/no-go.** Run E01. If the poison spreads (harm clearly above zero), continue. Then run Testbed B with a real model (`--backend openai|anthropic|ollama`) and confirm the poison also spreads with a real model. If it does not spread with a real model, stop and rethink the threat model ([13_roadmap_and_open_problems.md](13_roadmap_and_open_problems.md) lists options).

**Step 5 · Defend it (weeks 4–5).** Run E02–E10. Compare the immune defence with the plain Beta score (E05). If it is not better on harm or false suppression, the biology is decoration: drop the immune claim and publish the attack + benchmark instead.

**Faster path (about 2 weeks):** this repository already contains steps 2–5 in code. Day 1–2: install, run tests, read MIMPA's experiments section. Days 3–5: run E01 and Testbed B with a real model (go/no-go). Week 2: E02–E10 and first charts.

## Decision rules (write these on a sticky note)

| Result | Decision |
|---|---|
| Poison spreads with a real LLM, and the immune defence beats the Beta score and quorum with CIs that do not overlap | Go for a full paper (Q1 journal / top conference) |
| Poison spreads, but defences are about equal | Publish the attack study + benchmark; drop the immune claim |
| Poison does not spread with real LLMs | Stop after 3 weeks or change the threat model |

## The honest state of the project (December 2026)

* The core combination appears unpublished (see [03](03_related_work_and_novelty.md)), but at least four 2026 papers are close and must be cited.
* In the pilot simulation the immune defence cuts harm to honest agents by about 92% versus no defence and about 80% versus the Beta score, but it is **not clearly better than the bee-quorum defence**, and **two colluding attackers defeat it** when agent self-reports are accepted (E07, E08). These are real findings to report, and also openings for the paper: see [09_pilot_results.md](09_pilot_results.md) and [13](13_roadmap_and_open_problems.md).
* The simulation is a simplification. Real-LLM results (Testbed B) are the evidence that matters.
