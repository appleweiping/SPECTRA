"""Stateless LLM calls with a persistent cache.

Two backends share one call/cache/usage contract:

* ``claude-*`` models run through the headless Claude Code CLI (``claude -p``)
  with a replaced system prompt and no tools, so every call is a single
  stateless completion.  This is the default backend for the 2027 study.
* ``gpt-*`` models go through the OpenAI Python client (historical GPT-6.1-sol
  runs, replayable from ``data/llm_cache``).

Imports of either client are lazy, so analysis code works without them.
"""
from __future__ import annotations

import hashlib
import json
import os
import threading
import time
from pathlib import Path

from ..paths import ROOT

CACHE = Path(os.environ.get("SPECTRA_LLM_CACHE", ROOT / "data" / "llm_cache"))
USAGE = ROOT / "results" / "llm_usage.jsonl"
_lock = threading.Lock()
_sem = threading.Semaphore(int(os.environ.get("SPECTRA_LLM_CONCURRENCY", "8")))
# Aliases used by the run scripts.
MODELS = {
    "gpt": "gpt-6.1-sol",
    "openai": "gpt-6.1-sol",
    "gpt-mini": "gpt-6.1-sol",
    "gpt-6.1-sol": "gpt-6.1-sol",
    "gpt61-sol": "gpt-6.1-sol",
    "gpt-5.1": "gpt-5.1",
    "gpt5.1": "gpt-5.1",
    "gpt-5": "gpt-5",
    "gpt5": "gpt-5",
    "sonnet": "claude-sonnet-5-5",
    "opus": "claude-opus-5-5",
    "haiku": "claude-haiku-5-5",
    "fable": "claude-fable-5-2",
}
DEFAULT_MODEL = os.environ.get("SPECTRA_MODEL", "claude-sonnet-5-5")

# USD per one million tokens.  The configured GPT-6.1-sol gateway does not
# publish a USD tariff, so its default is deliberately zero rather than an
# invented price.  Operators can set the two SPECTRA_OPENAI_*_PRICE variables
# when an accountable tariff is available; token counts remain recorded either
# way.
_DEFAULT_PRICES = {
    "gpt-6.1-sol": (0.0, 0.0),
    "gpt-5.1": (1.25, 10.00),
    "gpt-5": (1.25, 10.00),
}


class LLMError(Exception):
    pass


# run_tag prefixes ("method|task|sSEED|") of cells that saw an unrecovered LLM failure.
# The benchmark runner refuses to record such cells so they are re-run instead of being
# silently scored with a deterministic fallback.
FAILED_TAGS: set = set()

# Seconds this process has spent on model calls that gave no answer: failed or timed-out attempts (counted when the
# attempt ends), the backoff sleeps after them and usage/rate-limit pauses (counted when the sleep starts).  The
# benchmark runner's per-cell watchdog does not count this time against a cell's wall-clock limit, so slowness of the
# model service never turns into a scored timeout; it is bounded by the retry and pause limits below instead.
LLM_STALL_S = 0.0


def _stall(seconds: float) -> None:
    global LLM_STALL_S
    with _lock:
        LLM_STALL_S += seconds


def _pause(seconds: float) -> None:
    """Sleep before a retry; the sleep is stall time."""
    _stall(seconds)
    time.sleep(seconds)


def call(prompt: str, system: str, model: str = DEFAULT_MODEL, run_tag: str = "", tag: str = "", timeout: int = 900,
         retries: int = 6, effort: str | None = None) -> dict:
    model_id = MODELS.get(model.lower(), model)
    is_claude = model_id.lower().startswith("claude")
    if not (is_claude or model_id.lower().startswith("gpt-") or model_id.lower().startswith(("o1", "o3", "o4"))):
        raise LLMError(f"Unsupported LLM model '{model}'. Use a claude-* or gpt-* model id.")
    key = hashlib.sha256(json.dumps([model_id, system, prompt, run_tag, effort]).encode()).hexdigest()
    cp = CACHE / key[:2] / f"{key}.json"
    if cp.exists():
        try:
            d = json.loads(cp.read_text())
        except (OSError, ValueError):        # unreadable entry (e.g. truncated by an old non-atomic write): a miss
            d = None
        if isinstance(d, dict):
            d["cached"] = True
            return d
    if is_claude:
        try:
            rec = _call_claude(prompt, system, model_id, timeout, retries, effort)
        except LLMError:
            with _lock:
                FAILED_TAGS.add(run_tag.rsplit("|c", 1)[0] + "|")
            raise
        _store(cp, rec, tag, run_tag)
        rec["cached"] = False
        return rec
    try:
        from openai import OpenAI
    except ImportError as exc:  # pragma: no cover - exercised in deployment
        raise LLMError(
            "The GPT backend requires the optional 'openai' package. "
            "Install it with: python -m pip install openai"
        ) from exc
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise LLMError("OPENAI_API_KEY is not set; refusing to make an unauthenticated GPT call")

    # The SDK uses HTTPS directly and does not create a console process.  This
    # keeps Windows runs headless (the project's CREATE_NO_WINDOW policy still
    # applies to any future subprocess-based launcher).
    # Long benchmark sweeps may opt into a bounded request lifetime while
    # retaining the historical 900 s / six-attempt defaults for normal runs.
    request_timeout = int(os.environ.get("SPECTRA_OPENAI_TIMEOUT", timeout))
    retry_count = int(os.environ.get("SPECTRA_OPENAI_RETRIES", retries))
    client = OpenAI(api_key=api_key, timeout=request_timeout)
    last = ""
    for attempt in range(retry_count):
        t0 = time.time()
        with _sem:
            try:
                kwargs = {
                    "model": model_id,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": prompt},
                    ],
                }
                # GPT family models support reasoning_effort on Chat
                # Completions.  Omit it when unset to preserve model defaults.
                if effort:
                    kwargs["reasoning_effort"] = effort
                max_completion_tokens = os.environ.get("SPECTRA_OPENAI_MAX_COMPLETION_TOKENS")
                if max_completion_tokens:
                    kwargs["max_completion_tokens"] = int(max_completion_tokens)
                p = client.chat.completions.create(**kwargs)
            except Exception as exc:
                last = f"{type(exc).__name__}: {exc}"
                _stall(time.time() - t0)
                if attempt + 1 < retry_count:
                    _pause(min(300, 15 * 2 ** attempt))
                continue
        dt = time.time() - t0
        try:
            choice = p.choices[0]
            text = choice.message.content or ""
        except Exception as exc:
            last = f"Malformed OpenAI response: {exc}"
            _stall(dt)
            if attempt + 1 < retry_count:
                _pause(min(300, 15 * 2 ** attempt))
            continue
        if not text.strip():
            last = "OpenAI returned an empty response"
            _stall(dt)
            if attempt + 1 < retry_count:
                _pause(min(300, 15 * 2 ** attempt))
            continue
        u = getattr(p, "usage", None)
        input_tokens = int(getattr(u, "prompt_tokens", 0) or 0)
        output_tokens = int(getattr(u, "completion_tokens", 0) or 0)
        # ``prompt_tokens`` already includes cached input in the Chat
        # Completions API.  Some compatible gateways expose ``input_tokens``
        # instead, so accept that spelling as a fallback.
        if not input_tokens:
            input_tokens = int(getattr(u, "input_tokens", 0) or 0)
        if not output_tokens:
            output_tokens = int(getattr(u, "output_tokens", 0) or 0)
        in_price, out_price = _prices_for(model_id)
        cost = input_tokens / 1_000_000 * in_price + output_tokens / 1_000_000 * out_price
        reported_model = getattr(p, "model", None) or model_id
        rec = {"text": text, "model": model_id, "seconds": round(dt, 2),
               "input_tokens": input_tokens,
               "output_tokens": output_tokens,
               "cost_usd": round(cost, 8),
               "reported_models": [reported_model]}
        _store(cp, rec, tag, run_tag)
        rec["cached"] = False
        return rec
    raise LLMError(f"LLM call failed after {retry_count} attempts: {last}")


def _store(cp: Path, rec: dict, tag: str, run_tag: str) -> None:
    cp.parent.mkdir(parents=True, exist_ok=True)
    tmp = cp.with_suffix(f".tmp{os.getpid()}_{threading.get_ident()}")    # atomic: a killed cell leaves no partial entry
    tmp.write_text(json.dumps(rec))
    os.replace(tmp, cp)
    with _lock:
        USAGE.parent.mkdir(parents=True, exist_ok=True)
        with open(USAGE, "a") as f:
            f.write(json.dumps({"t": time.time(), "tag": tag, "run_tag": run_tag,
                                **{k: v for k, v in rec.items() if k != "text"}}) + "\n")


def _call_claude(prompt: str, system: str, model_id: str, timeout: int, retries: int,
                 effort: str | None) -> dict:
    """One stateless completion through the headless Claude Code CLI.

    The default Claude Code system prompt is replaced by ``system`` and every
    tool is disabled, so the call is a plain completion.  The prompt goes
    through stdin to avoid argument-length limits.  The process runs in an
    empty scratch directory so no project instructions are picked up.
    """
    import shutil
    import subprocess
    import tempfile
    binary = os.environ.get("SPECTRA_CLAUDE_BIN") or shutil.which("claude")
    if not binary:
        raise LLMError("claude CLI not found; install Claude Code or set SPECTRA_CLAUDE_BIN")
    cmd = [binary, "-p", "--model", model_id, "--system-prompt", system, "--tools", "",
           "--output-format", "json", "--no-session-persistence", "--strict-mcp-config",
           "--setting-sources", ""]
    eff = effort or os.environ.get("SPECTRA_CLAUDE_EFFORT")
    if eff:
        cmd += ["--effort", eff]
    request_timeout = int(os.environ.get("SPECTRA_CLAUDE_TIMEOUT", timeout))
    retry_count = int(os.environ.get("SPECTRA_CLAUDE_RETRIES", retries))
    limit_wait = float(os.environ.get("SPECTRA_RATE_LIMIT_WAIT_H", "6")) * 3600
    waited = 0.0
    last = ""
    attempt = 0
    while attempt < retry_count:
        attempt += 1
        t0 = time.time()
        with _sem:
            work = tempfile.mkdtemp(prefix="spectra_llm_")
            try:
                p = subprocess.run(cmd, input=prompt, capture_output=True, text=True,
                                   timeout=request_timeout, cwd=work)
            except subprocess.TimeoutExpired:
                last = f"claude CLI timed out after {request_timeout}s"
                p = None
            finally:
                shutil.rmtree(work, ignore_errors=True)
        dt = time.time() - t0
        if p is not None:
            try:
                d = json.loads(p.stdout)
            except Exception:
                d = None
                last = f"unparseable CLI output (rc={p.returncode}): {(p.stdout or p.stderr)[-400:]}"
            if d is not None:
                text = d.get("result") or ""
                if d.get("is_error") or not text.strip():
                    last = f"CLI error: {str(d.get('result') or d.get('subtype'))[:400]}"
                else:
                    u = d.get("usage") or {}
                    input_tokens = int(u.get("input_tokens", 0) or 0) + int(u.get("cache_read_input_tokens", 0) or 0) \
                        + int(u.get("cache_creation_input_tokens", 0) or 0)
                    output_tokens = int(u.get("output_tokens", 0) or 0)
                    reported = list((d.get("modelUsage") or {}).keys()) or [model_id]
                    return {"text": text, "model": model_id, "seconds": round(dt, 2),
                            "input_tokens": input_tokens, "output_tokens": output_tokens,
                            "cost_usd": round(float(d.get("total_cost_usd") or 0.0), 8),
                            "reported_models": reported}
        _stall(dt)                          # the attempt failed or timed out
        low = last.lower()
        if ("limit" in low or "rate" in low or "overloaded" in low or "529" in low) and waited < limit_wait:
            # Usage or rate limit: pause instead of failing the cell.
            _pause(600)
            waited += 600
            attempt -= 1
            continue
        if attempt < retry_count:
            _pause(min(240, 10 * 2 ** attempt))
    raise LLMError(f"Claude CLI call failed after {retry_count} attempts: {last}")


def _prices_for(model_id: str) -> tuple[float, float]:
    """Return (input, output) USD/M tokens, with environment overrides."""
    base = model_id.lower()
    # Prefix matching lets dated model IDs (e.g. gpt-5.1-2026-...) use the
    # corresponding published price while still allowing explicit overrides.
    in_default, out_default = next(
        (v for k, v in _DEFAULT_PRICES.items() if base == k or base.startswith(k + "-")),
        (0.0, 0.0),
    )
    def env_price(name: str, default: float) -> float:
        raw = os.environ.get(name)
        if raw is None:
            return default
        try:
            return float(raw)
        except ValueError as exc:
            raise LLMError(f"{name} must be a number, got {raw!r}") from exc
    return (
        env_price("SPECTRA_OPENAI_INPUT_PRICE_USD_PER_MILLION", in_default),
        env_price("SPECTRA_OPENAI_OUTPUT_PRICE_USD_PER_MILLION", out_default),
    )


def extract_block(text: str, lang: str) -> str | None:
    """Return the LAST fenced code block of the given language (or any if lang='')."""
    import re
    blocks = re.findall(r"```(\w*)\s*\n(.*?)```", text, re.S)
    cands = [b for l, b in blocks if (not lang or l.lower() == lang)]
    return cands[-1] if cands else None


def extract_json(text: str, merge: bool = True):
    """Parse ```json blocks. With merge=True all dict blocks are merged in order (later keys win), because models
    often split e.g. {"action": ...} and {"params": ..., "bounds": ...} into separate blocks."""
    import re
    if merge:
        merged, found = {}, False
        for lang, body in re.findall(r"```(\w*)\s*\n(.*?)```", text, re.S):
            if lang.lower() not in ("json", ""):
                continue
            try:
                d = json.loads(body)
            except Exception:
                continue
            if isinstance(d, dict):
                merged.update(d); found = True
        if found:
            return merged
    b = extract_block(text, "json")
    for cand in ([b] if b else []) + [text]:
        if not cand:
            continue
        try:
            return json.loads(cand)
        except Exception:
            s, e = cand.find("{"), cand.rfind("}")
            if s >= 0 and e > s:
                try:
                    return json.loads(cand[s:e + 1])
                except Exception:
                    pass
    return None
