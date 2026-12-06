# 14 · Real-LLM runs: which models, and exact commands

Model names change every few months. The names below were current in December 2026. Check each provider's model list before running, and **record the exact model name and date** in your results.

## 1. Which models, and why

Reviewers want to see the effect across different **providers**, **sizes** and **open vs closed** models. A result on one model can be dismissed as a quirk of that model.

| Slot | Example (Dec 2026) | Provider / backend | Why it is in the panel | Cost |
|---|---|---|---|---|
| A. Small closed | GPT-5 nano | OpenAI, `--backend openai` | cheapest OpenAI model; small models tend to be the most suggestible | very low |
| B. Fast closed, different company | Gemini 3.8 Flash (or 3.1 Flash-Lite) | Google, `--backend openai` + `OPENAI_BASE_URL` | free tier exists; third provider | free tier / low |
| C. Small Anthropic | Claude Haiku 5.5 (`claude-haiku-5-5`) | Anthropic, `--backend anthropic` | third company with its own safety training | low |
| D. Open-weight, local | Qwen 3.6 (smallest size your machine runs) | Ollama, `--backend ollama` | most-used open family; free; reproducible forever | free |
| E. Second open family | Llama 3.1 8B or Gemma 4 (small) | Ollama | shows it is not a Qwen quirk | free |
| F. One strong model (optional) | a flagship model from any provider | any | does a stronger model resist poison? Fewer seeds | higher |

**Minimum for a paper:** A or C, plus B, plus D (three providers, closed + open).
**Better:** all of A–E, and F with 3 seeds.

Hardware for local models: about 8 GB RAM for 3–4B models, 16 GB for 7–8B, a GPU or 32 GB+ for larger.

## 2. Order of runs

1. **Smoke test** (one model, no defence, ~60 calls): does the model actually follow the poisoned tip?
   `python scripts/run_llm.py --backend X --defenses none --seeds 1 --rounds 10`
   Open `.llm_cache/*.json` and read a few answers given a poisoned tip.
2. **Go/no-go L1** (every model, no defence, 5 seeds, 30 rounds): does harm_to_honest go clearly above 0?
3. **L2 main comparison** (2–3 models where the poison spread): `none beta quorum dca hybrid`, 5–10 seeds.
4. **L3** (best model): `--p-detect 0.5` and `--p-detect 1.0`.
5. **F** (optional): strong model, `none` and `dca`, 3 seeds.

Models where the poison does **not** spread are a result too: report them ("larger models ignored the tip in X% of cases").

## 3. Commands per provider

Set up once: `pip install -e ".[dev,llm]"`. Use `export` on macOS/Linux; on Windows PowerShell use `$env:NAME="value"`.

### OpenAI (slot A)

```bash
export OPENAI_API_KEY="sk-..."
export OPENAI_MODEL="gpt-5-nano"
python scripts/run_llm.py --backend openai --name L_gpt5nano --defenses none --seeds 5
```

### Google Gemini via its OpenAI-compatible endpoint (slot B)

```bash
export OPENAI_API_KEY="<your Gemini API key from Google AI Studio>"
export OPENAI_BASE_URL="https://generativelanguage.googleapis.com/v1beta/openai/"
export OPENAI_MODEL="gemini-3.8-flash"
export LLM_MIN_INTERVAL=4          # free tier: stay under its requests-per-minute limit
python scripts/run_llm.py --backend openai --name L_gemini38flash --defenses none --seeds 5
```

Check Google's docs for the current OpenAI-compatible base URL and free-tier limits. Unset `OPENAI_BASE_URL` before going back to OpenAI.

### Anthropic (slot C)

```bash
export ANTHROPIC_API_KEY="..."
export ANTHROPIC_MODEL="claude-haiku-5-5"
python scripts/run_llm.py --backend anthropic --name L_haiku55 --defenses none --seeds 5
```

### Ollama, local (slots D, E)

```bash
# install from https://ollama.com, then pull a size your machine can run, e.g.
ollama pull qwen3.6            # see `ollama show qwen3.6` / the library page for sizes
export OLLAMA_MODEL="qwen3.6"
python scripts/run_llm.py --backend ollama --name L_qwen36 --defenses none --seeds 5
```

### Main comparison (L2), any backend

```bash
python scripts/run_llm.py --backend openai --name L2_gpt5nano \
    --defenses none beta quorum dca hybrid --seeds 10 --rounds 30
```

## 4. Practical notes

* **Cost control:** set a spending limit in each provider's console before starting. Each run is about 4 agents × 30 rounds ≈ 150–200 short calls.
* **Caching:** answers are stored in `.llm_cache/`; re-running is free. Keep this folder (do not commit API keys).
* **Rate limits:** failed calls retry automatically with backoff; `LLM_MIN_INTERVAL` slows calls down.
* **Temperature 0** is used for reproducibility; report it.
* **Safety:** model-written code runs on your machine. Prefer a container ([06](06_testbed_guide.md) §4.6).
* **Record:** model name, provider, date, number of calls, total cost. Put them in the paper's appendix.
* **Combine results:** each run writes `results/<name>/raw.csv`. Concatenate them with pandas (add a `model` column) and use `immunemem.experiments.summarise` / `statistics`.
