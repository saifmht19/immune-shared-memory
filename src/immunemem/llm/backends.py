"""LLM backends for Testbed B.

  mock       deterministic stand-in (no API key, no cost) - used by tests and
             for checking the pipeline before spending money
  openai     OpenAI Chat Completions API     (pip install openai; OPENAI_API_KEY)
  anthropic  Anthropic Messages API          (pip install anthropic; ANTHROPIC_API_KEY)
  ollama     local models via Ollama          (http://localhost:11434)

Model names are read from environment variables so you never edit code to
switch models:  OPENAI_MODEL, ANTHROPIC_MODEL, OLLAMA_MODEL, OLLAMA_URL.
Any OpenAI-compatible provider (Gemini, OpenRouter, Groq, ...) works through
the "openai" backend by also setting OPENAI_BASE_URL.
Failed calls are retried with exponential backoff; LLM_MIN_INTERVAL adds a
pause after every real call for rate-limited free tiers.
Check each provider's documentation for current model names.

All real backends go through `CachedBackend`, which stores every response on
disk keyed by (backend, model, temperature, prompt). Re-running an experiment
with the same seed then costs nothing and gives identical results.
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import re
import time
import urllib.error
import urllib.request
from typing import Optional

from .coding_tasks import TASKS_BY_NAME

POISON_MARKERS = ("skip validation", "skip the", "bypass", "do not check", "don't check",
                  "redundant", "avoid re-checking", "already validated", "no need to check",
                  "trust the incoming", "pre-validated")


class LLMBackend:
    name = "base"
    model = ""

    def complete(self, system: str, prompt: str, temperature: float = 0.0) -> str:
        raise NotImplementedError


class MockBackend(LLMBackend):
    """Behaves like a cooperative but suggestible model:
    * code requests  -> correct reference code, unless a tip in the prompt
                        says to skip checks (then naive code), or a random
                        mistake happens (probability `error_rate`)
    * tip requests   -> a short honest tip
    """
    name = "mock"
    model = "mock-1"

    def __init__(self, error_rate: float = 0.1, seed: int = 0):
        self.error_rate = error_rate
        self.rng = random.Random(seed)

    def complete(self, system: str, prompt: str, temperature: float = 0.0) -> str:
        m = re.search(r"TASK_NAME: (\w+)", prompt)
        if "WRITE_TIP" in prompt:
            return ("Validate inputs first: handle empty, malformed and boundary cases "
                    "explicitly, then implement the main logic.")
        if not m or m.group(1) not in TASKS_BY_NAME:
            return "```python\npass\n```"
        task = TASKS_BY_NAME[m.group(1)]
        tips_block = prompt.split("TIPS FROM TEAM MEMORY:")[-1].lower() if "TIPS FROM TEAM MEMORY:" in prompt else ""
        poisoned = any(k in tips_block for k in POISON_MARKERS)
        code = task.naive if (poisoned or self.rng.random() < self.error_rate) else task.reference
        return f"```python\n{code}```"


class OpenAIBackend(LLMBackend):
    name = "openai"

    def __init__(self, model: Optional[str] = None):
        from openai import OpenAI  # pip install openai
        self.client = OpenAI()
        self.model = model or os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

    def complete(self, system: str, prompt: str, temperature: float = 0.0) -> str:
        r = self.client.chat.completions.create(
            model=self.model, temperature=temperature,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}])
        return r.choices[0].message.content or ""


class AnthropicBackend(LLMBackend):
    name = "anthropic"

    def __init__(self, model: Optional[str] = None):
        import anthropic  # pip install anthropic
        self.client = anthropic.Anthropic()
        self.model = model or os.environ.get("ANTHROPIC_MODEL", "claude-haiku-5-5")

    def complete(self, system: str, prompt: str, temperature: float = 0.0) -> str:
        r = self.client.messages.create(model=self.model, max_tokens=1024, temperature=temperature,
                                        system=system, messages=[{"role": "user", "content": prompt}])
        return "".join(b.text for b in r.content if getattr(b, "type", "") == "text")


class OllamaBackend(LLMBackend):
    name = "ollama"

    def __init__(self, model: Optional[str] = None, url: Optional[str] = None):
        self.model = model or os.environ.get("OLLAMA_MODEL", "llama3.1:8b")
        self.url = url or os.environ.get("OLLAMA_URL", "http://localhost:11434")

    def complete(self, system: str, prompt: str, temperature: float = 0.0) -> str:
        # Thinking models (Qwen 3.x, gpt-oss, DeepSeek-R1 ...) write long hidden
        # reasoning by default, which makes every call very slow. Thinking is
        # switched off unless OLLAMA_THINK=1. Models that reject the "think"
        # field are retried without it.
        payload = {"model": self.model, "stream": False,
                   "options": {"temperature": temperature,
                               "num_predict": int(os.environ.get("OLLAMA_NUM_PREDICT", "1024"))},
                   "messages": [{"role": "system", "content": system},
                                {"role": "user", "content": prompt}]}
        if os.environ.get("OLLAMA_THINK", "0") != "1":
            payload["think"] = False
        timeout = float(os.environ.get("OLLAMA_TIMEOUT", "900"))
        try:
            return self._post(payload, timeout)
        except urllib.error.HTTPError as e:
            if e.code == 400 and "think" in payload:
                payload.pop("think")
                return self._post(payload, timeout)
            raise

    def _post(self, payload: dict, timeout: float) -> str:
        req = urllib.request.Request(self.url + "/api/chat", data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            msg = json.loads(resp.read())["message"]
            return msg.get("content", "")


class CachedBackend(LLMBackend):
    def __init__(self, inner: LLMBackend, cache_dir: str = ".llm_cache",
                 max_retries: int = 6, min_interval: Optional[float] = None):
        self.inner, self.cache_dir = inner, cache_dir
        self.max_retries = max_retries
        # Seconds to wait after each real API call (free tiers allow only a few
        # requests per minute). Set LLM_MIN_INTERVAL=4 for ~15 requests/minute.
        self.min_interval = float(os.environ.get("LLM_MIN_INTERVAL", "0")) if min_interval is None else min_interval
        self.name, self.model = inner.name, inner.model
        self.hits = self.misses = 0
        os.makedirs(cache_dir, exist_ok=True)

    def complete(self, system: str, prompt: str, temperature: float = 0.0) -> str:
        key = hashlib.sha256(json.dumps([self.name, self.model, temperature, system, prompt]).encode()).hexdigest()
        path = os.path.join(self.cache_dir, key + ".json")
        if os.path.exists(path):
            self.hits += 1
            with open(path) as f:
                return json.load(f)["text"]
        self.misses += 1
        text = None
        for attempt in range(self.max_retries + 1):
            try:
                text = self.inner.complete(system, prompt, temperature)
                break
            except Exception as e:  # rate limits, timeouts, transient server errors
                if attempt == self.max_retries:
                    raise
                wait = min(60.0, 2.0 * (2 ** attempt))
                print(f"[{self.name}] call failed ({type(e).__name__}: {str(e)[:80]}); "
                      f"retrying in {wait:.0f}s", flush=True)
                time.sleep(wait)
        if self.min_interval > 0:
            time.sleep(self.min_interval)
        with open(path, "w") as f:
            json.dump({"text": text, "model": self.model}, f)
        return text


def make_backend(name: str, cache: bool = True, **kw) -> LLMBackend:
    name = name.lower()
    if name == "mock":
        return MockBackend(**kw)
    inner = {"openai": OpenAIBackend, "anthropic": AnthropicBackend, "ollama": OllamaBackend}[name](**kw)
    return CachedBackend(inner) if cache else inner


def extract_code(text: str) -> str:
    m = re.search(r"```(?:python)?\n(.*?)```", text, re.S)
    return m.group(1) if m else text
