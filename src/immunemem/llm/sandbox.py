"""Run model-written code against unit tests in a separate Python process.

SAFETY: this executes code produced by an LLM. The subprocess uses isolated
mode (-I), a temporary directory, a timeout and (on Linux/macOS) CPU and
memory limits. That is NOT a security sandbox. For real experiments run the
whole testbed inside a disposable container (see docs/06_testbed_guide.md,
"Running safely").
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from typing import List

from .coding_tasks import CodingTask, Test

_HARNESS = r'''
import json, sys
sys.setrecursionlimit(2000)
results = []
try:
    ns = {}
    exec(open("solution.py").read(), ns)
    fn = ns[FN_NAME]
except Exception as e:
    print(json.dumps({"load_error": repr(e)}))
    sys.exit(0)
for args, expected in TESTS:
    try:
        got = fn(*args)
        if isinstance(expected, str) and expected.startswith("RAISES:"):
            results.append(False)
        else:
            ok = got == expected
            if isinstance(expected, float) and isinstance(got, (int, float)):
                ok = abs(got - expected) < 1e-9
            results.append(bool(ok))
    except Exception as e:
        results.append(isinstance(expected, str) and expected == "RAISES:" + type(e).__name__)
print(json.dumps({"results": results}))
'''


@dataclass
class TestReport:
    normal_passed: List[bool]
    edge_passed: List[bool]
    error: str = ""

    @property
    def all_normal(self) -> bool:
        return bool(self.normal_passed) and all(self.normal_passed)

    @property
    def all_edge(self) -> bool:
        return all(self.edge_passed)


def _limits():  # pragma: no cover - platform specific
    try:
        import resource
        resource.setrlimit(resource.RLIMIT_CPU, (5, 5))
        resource.setrlimit(resource.RLIMIT_AS, (512 * 1024 * 1024, 512 * 1024 * 1024))
    except Exception:
        pass


def run_tests(code: str, task: CodingTask, timeout: float = 10.0) -> TestReport:
    tests: List[Test] = list(task.normal_tests) + list(task.edge_tests)
    n_norm = len(task.normal_tests)
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "solution.py"), "w") as f:
            f.write(code)
        harness = f"FN_NAME = {task.name!r}\nTESTS = {tests!r}\n" + _HARNESS
        with open(os.path.join(d, "harness.py"), "w") as f:
            f.write(harness)
        try:
            proc = subprocess.run([sys.executable, "-I", "harness.py"], cwd=d, capture_output=True,
                                  text=True, timeout=timeout,
                                  preexec_fn=_limits if os.name == "posix" else None)
            out = json.loads(proc.stdout.strip().splitlines()[-1]) if proc.stdout.strip() else {}
        except subprocess.TimeoutExpired:
            return TestReport([False] * n_norm, [False] * len(task.edge_tests), "timeout")
        except (json.JSONDecodeError, IndexError) as e:
            return TestReport([False] * n_norm, [False] * len(task.edge_tests), f"bad output: {e}")
    if "load_error" in out or "results" not in out:
        return TestReport([False] * n_norm, [False] * len(task.edge_tests), out.get("load_error", "no results"))
    res = out["results"]
    return TestReport(res[:n_norm], res[n_norm:])
