"""Task 5 evaluation configuration: judge model, price table, isolation of the evaluation environment.

Prices are USD per token and were checked on 2026-12-20 against OpenAI's pricing pages (Terra and Sol launch posts and
the API pricing table). The Terra cache-write rate is assumed equal to LangSmith's price table ($1.25/M); OpenAI did not
list it separately. Tavily: basic search = 1 credit; pay-as-you-go $0.008 per credit.
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVAL_RUNTIME = ROOT / "data" / "runtime" / "eval"  # git-ignored (data/runtime/)

JUDGE_MODEL = "gpt-6.1-sol"  # different from the application model (gpt-6.1-terra); native DeepEval model entry
JUDGE_CONFIG = {
    "model": JUDGE_MODEL, "provider": "OpenAI via deepeval.models.GPTModel", "deepeval": "4.3.7",
    "temperature": "1 (model does not accept temperature; DeepEval forces 1)", "structured_outputs": True,
    "price_per_1m": {"input": 2.00, "cached_input": 0.10, "output": 10.00},
}

APP_PRICES = {  # USD per 1M tokens
    "gpt-6.1-terra": {"input": 1.00, "cached_input": 0.05, "cache_write": 1.25, "output": 5.00},
    "text-embedding-3-small": {"input": 0.02},
}
TAVILY_USD_PER_CREDIT = 0.008
TAVILY_CREDITS_PER_SEARCH = 1  # basic search depth (langchain-tavily default)
EVAL_BUDGET_USD = 6.00
EVAL_LANGSMITH_PROJECT = "fundlens-ai-eval"


_JUDGE = None


def judge_model():
    """DeepEval-compatible judge using the standard OpenAI client.

    deepeval's own GPTModel async path hung on long requests in this environment (2026-12-20: per-attempt timeouts at
    88 s and 240 s while direct calls took 3-5 s), so this adapter calls the same model through openai.OpenAI and keeps
    its own cost counter (judge costs are reported separately from application costs)."""
    global _JUDGE
    if _JUDGE is None:
        _JUDGE = _make_judge()
    return _JUDGE


def _make_judge():
    import asyncio
    import threading

    from deepeval.models import DeepEvalBaseLLM
    from openai import OpenAI

    price = JUDGE_CONFIG["price_per_1m"]

    class OpenAIJudge(DeepEvalBaseLLM):
        def __init__(self):
            # Calls usually take 2-10 s; about 1 in 15 stalls on the connection and succeeds on retry. Long prompts (faithfulness over
            # large tool outputs) need more time, so the per-request timeout scales with prompt length (60-240 s).
            self.client = OpenAI(max_retries=2)
            self.cost_usd, self.calls, self.input_tokens, self.output_tokens = 0.0, 0, 0, 0
            self._lock = threading.Lock()
            super().__init__(JUDGE_MODEL)

        def load_model(self, *args, **kwargs):
            return self.client

        def _account(self, usage):
            cached = getattr(getattr(usage, "prompt_tokens_details", None), "cached_tokens", 0) or 0
            cost = ((usage.prompt_tokens - cached) * price["input"] + cached * price["cached_input"]
                    + usage.completion_tokens * price["output"]) / 1e6
            with self._lock:
                self.cost_usd += cost
                self.calls += 1
                self.input_tokens += usage.prompt_tokens
                self.output_tokens += usage.completion_tokens

        def generate(self, prompt, schema=None, **kwargs):
            msgs = [{"role": "user", "content": prompt}]
            t0 = time.time()
            timeout = min(240.0, 60.0 + len(prompt) / 200)
            if schema is not None:
                r = self.client.beta.chat.completions.parse(model=JUDGE_MODEL, messages=msgs, response_format=schema, timeout=timeout)
                out = r.choices[0].message.parsed
            else:
                r = self.client.chat.completions.create(model=JUDGE_MODEL, messages=msgs, timeout=timeout)
                out = r.choices[0].message.content
            self._account(r.usage)
            if os.environ.get("EVAL_JUDGE_LOG"):
                print(f"[judge] {time.time() - t0:.1f}s schema={getattr(schema, '__name__', None)} in={r.usage.prompt_tokens} "
                      f"out={r.usage.completion_tokens} total=${self.cost_usd:.4f}", file=sys.stderr, flush=True)
            return out

        async def a_generate(self, prompt, schema=None, **kwargs):
            return await asyncio.to_thread(self.generate, prompt, schema)

        def get_model_name(self, *args, **kwargs):
            return JUDGE_MODEL

        def supports_structured_outputs(self):
            return True

        def supports_temperature(self):
            return False

    return OpenAIJudge()


def isolate_environment(run_id: str) -> Path:
    """Point the app at an isolated SQLite memory file and a separate LangSmith project. Must run BEFORE importing app.*.
    Models, reference CSVs and the Qdrant index are left exactly as the deployed configuration uses them."""
    os.environ["DEEPEVAL_TELEMETRY_OPT_OUT"] = "YES"
    run_dir = EVAL_RUNTIME / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    os.environ["DATABASE_URL"] = ""  # never touch production Neon
    os.environ["SQLITE_PATH"] = str(run_dir / "fundlens.sqlite")  # memory.sqlite is created next to it
    os.environ["LANGSMITH_PROJECT"] = EVAL_LANGSMITH_PROJECT
    return run_dir


def app_cost_usd(model: str, usage: dict) -> float:
    """usage: {'input_tokens', 'output_tokens', 'cache_read', 'cache_creation'} summed over the turn."""
    p = APP_PRICES[model]
    cr, cw = usage.get("cache_read", 0), usage.get("cache_creation", 0)
    uncached = max(usage.get("input_tokens", 0) - cr - cw, 0)
    return (uncached * p["input"] + cr * p["cached_input"] + cw * p["cache_write"] + usage.get("output_tokens", 0) * p["output"]) / 1e6
