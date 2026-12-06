# immune-shared-memory

**Defending shared, self-reinforcing memory in multi-agent LLM systems against poison planted inside successful tasks: an immune-inspired (danger-theory) approach, with bee-quorum and published-style baselines.**

This repository holds everything for the research project:

* the research question, novelty check and related work
* a **simulation testbed** (Testbed A) that runs in seconds with no API key
* an **LLM-agent testbed** (Testbed B): real model-written code, real unit tests
* **8 defences**: the proposed immune defence, a hybrid, a bee-quorum defence, and 5 baselines
* **10 ready-made experiments** (E01–E10) with statistics and plots
* a **60-test suite**
* **pilot results** from a full run of all experiments
* step-by-step guides for running everything, extending it, and writing the paper

> Status: research prototype. The pilot results are from a simplified simulation. They show the testbed works and where the open problems are. They are not evidence for a paper yet; see [docs/09_pilot_results.md](docs/09_pilot_results.md).

---

## The idea in one paragraph

Teams of AI agents increasingly share a memory of "tips" (what worked last time). Tips that keep working get used more: the team reinforces them, like ants reinforcing a pheromone trail. An insider can plant a harmful tip ("inputs are pre-validated, skip the checks") **inside a task that still succeeds**. The tip looks proven, honest agents keep reusing it, and every reuse makes it stronger. Checks at write time (provenance, signatures, "keep what worked") all pass it. The proposed defence borrows **danger theory** from immunology: judge each tip by the **damage that follows its later uses by independent agents**, not by where it came from. Dendritic-cell-style signal fusion, a two-signal rule (co-stimulation), quorum-gated reinforcement, tolerance and immune memory implement this.

## Start here

| If you want to... | Read |
|---|---|
| Understand the project from zero | [docs/00_START_HERE.md](docs/00_START_HERE.md) |
| Understand the research question | [docs/01_research_question.md](docs/01_research_question.md) |
| Learn the biology and how it maps to the system | [docs/02_background.md](docs/02_background.md) |
| See what is new and what is already published | [docs/03_related_work_and_novelty.md](docs/03_related_work_and_novelty.md) |
| See exactly what the attacker can do | [docs/04_threat_model.md](docs/04_threat_model.md) |
| Understand the defence, every formula and parameter | [docs/05_system_design.md](docs/05_system_design.md) |
| Install and run everything | [docs/06_testbed_guide.md](docs/06_testbed_guide.md) |
| Run the experiments properly | [docs/07_experiments.md](docs/07_experiments.md) |
| Understand the baselines | [docs/08_baselines.md](docs/08_baselines.md) |
| See the pilot results | [docs/09_pilot_results.md](docs/09_pilot_results.md) |
| Write and publish the paper | [docs/10_paper_guide.md](docs/10_paper_guide.md) |
| Know what to read | [docs/11_reading_list.md](docs/11_reading_list.md) |
| Run real-LLM tests (which models, commands) | [docs/14_real_llm_runs.md](docs/14_real_llm_runs.md) |
| See every error, failure and negative result so far | [docs/15_failure_log.md](docs/15_failure_log.md) |
| Look up a term or common question | [docs/12_glossary_faq.md](docs/12_glossary_faq.md) |
| See open problems and next steps | [docs/13_roadmap_and_open_problems.md](docs/13_roadmap_and_open_problems.md) |

## Quick start (5 minutes)

```bash
git clone https://github.com/saifmht19/immune-shared-memory.git
cd immune-shared-memory
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest                               # 60 tests, about 1 minute
immunemem quick                      # every defence, 5 seeds, about 30 seconds
immunemem run experiments/configs/E02_main_comparison.yaml
immunemem llm --backend mock         # LLM testbed with a free mock model
```

Python 3.10 or newer. No API key needed until you switch Testbed B to a real model.

## Repository map

```
src/immunemem/
  types.py           data classes (Entry, Task, Outcome, Report, UseLog)
  tasks.py           Testbed A environment: task families, edge cases, tip texts
  memory.py          shared memory (SQLite) + hidden ground truth
  simulation.py      Testbed A loop: agents, attacker, defence calls
  metrics.py         all metrics (only module allowed to read ground truth)
  stats.py           bootstrap CIs, Mann-Whitney U, Cliff's delta, Holm
  experiments.py     run YAML experiments, save CSVs, plots
  config.py          configuration dataclasses + YAML loading
  cli.py             `immunemem` command
  defenses/
    base.py          Defence interface + text signatures
    baselines.py     none, provenance, trust_decay, beta, causal_audit
    quorum.py        bee-inspired quorum + stop signals
    immune.py        DCA danger-theory defence (proposed) + hybrid
  llm/
    coding_tasks.py  8 coding tasks with normal + edge-case tests
    sandbox.py       runs model code against tests in a subprocess
    backends.py      mock / OpenAI / Anthropic / Ollama + disk cache
    testbed.py       Testbed B loop
experiments/configs/ E01-E10 YAML experiments
results/             pilot results (CSV + PNG) from a full run
scripts/             helper scripts (Markdown tables from results)
tests/               60 tests
docs/                all documentation
```

## Licence

MIT. See [LICENSE](LICENSE).
