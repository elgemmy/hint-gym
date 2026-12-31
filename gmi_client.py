"""Small stdlib client for GMI Cloud's OpenAI-style chat endpoint, with a hard spend cap.

Every paid attempt is reserved in an append-only ledger at its worst-case cost
BEFORE the request is sent, then settled from the returned token usage. If the
outcome is unknown (timeout, crash, missing usage), the worst case stays booked.
The cap is therefore on our estimate. GMI's billing page is the real invoice.
"""
from __future__ import annotations

import contextlib
import fcntl
import json
import math
import os
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

DEFAULT_BASE_URL = "https://api.gmi-serving.com/v1"
RETRYABLE = {429, 500, 502, 503, 504}
# Rejected before any generation, so the reservation can be released.
NOT_BILLED = {400, 401, 403, 404, 413, 422, 429}


class GMIError(RuntimeError):
    """details holds the metadata of a reply that arrived but had no usable text."""

    def __init__(self, message, details=None):
        super().__init__(message)
        self.details = details or {}


class BudgetExceeded(GMIError):
    pass


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None  # never forward the API key to another location


def _http(url, body, headers, timeout):
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    opener = urllib.request.build_opener(_NoRedirect)
    try:
        with opener.open(request, timeout=timeout) as response:
            return response.status, dict(response.headers), response.read()
    except urllib.error.HTTPError as error:
        return error.code, dict(error.headers or {}), error.read()


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def _count(value):
    return value if type(value) is int and value >= 0 else None


class Ledger:
    """JSONL file shared safely by several processes. One line per event."""

    def __init__(self, path, cap_usd):
        cap = float(cap_usd)
        if not math.isfinite(cap) or cap <= 0:
            raise ValueError("cap_usd must be a positive finite number")
        self.path, self.cap = Path(path), cap
        self.path.parent.mkdir(parents=True, exist_ok=True)

    @contextlib.contextmanager
    def _locked(self):
        with open(self.path, "a+", encoding="utf-8") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            yield handle

    @staticmethod
    def _total(handle):
        handle.seek(0)
        costs = {}
        for number, line in enumerate(handle, 1):
            try:
                row = json.loads(line)
                cost = float(row["cost_usd"])
                key = row["attempt_id"]
            except (ValueError, KeyError, TypeError) as error:
                raise GMIError(f"ledger line {number} is unreadable; refusing to spend") from error
            if not math.isfinite(cost) or cost < 0:
                raise GMIError(f"ledger line {number} has an invalid cost; refusing to spend")
            costs[key] = cost  # the settlement replaces the reservation
        return sum(costs.values())

    @staticmethod
    def _append(handle, row):
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        handle.flush()
        os.fsync(handle.fileno())

    def spent(self):
        with self._locked() as handle:
            return self._total(handle)

    def reserve(self, row):
        with self._locked() as handle:
            spent = self._total(handle)
            if spent + row["cost_usd"] > self.cap:
                raise BudgetExceeded(
                    f"cap ${self.cap:.4f}: ${spent:.6f} booked, next call could cost ${row['cost_usd']:.6f}"
                )
            self._append(handle, row)

    def settle(self, row):
        with self._locked() as handle:
            self._append(handle, row)


class GMIClient:
    def __init__(self, *, ledger, prices, api_key=None, base_url=DEFAULT_BASE_URL,
                 transport=_http, timeout=120, max_attempts=3, sleep=time.sleep):
        url = urlparse(base_url)
        local = url.hostname in {"127.0.0.1", "localhost", "::1"}
        if url.scheme != "https" and not (url.scheme == "http" and local):
            raise ValueError("base_url must use https")
        self._key = api_key or os.environ.get("GMI_API_KEY")
        if not self._key:
            raise GMIError("GMI_API_KEY is not set")
        self.ledger, self.prices = ledger, prices
        self.url = base_url.rstrip("/") + "/chat/completions"
        self.transport, self.timeout = transport, timeout
        self.max_attempts, self.sleep = max_attempts, sleep

    def _cost(self, model, prompt_tokens, completion_tokens):
        price = self.prices[model]
        return (prompt_tokens * price["input_per_million"]
                + completion_tokens * price["output_per_million"]) / 1_000_000

    def chat(self, *, model, messages, max_tokens, run_id, temperature=0, extra=None,
             token_field="max_tokens"):
        """Return text, usage, model and ids. Raises GMIError without leaking the key.

        temperature=None leaves the field out. token_field names the reply limit, for
        models that only accept max_completion_tokens. Both spellings are cost-bounded.
        """
        if token_field not in ("max_tokens", "max_completion_tokens"):
            raise ValueError("unknown token_field")
        if model not in self.prices:
            raise GMIError(f"no price for {model!r}; refusing to spend blind")
        for field in ("input_per_million", "output_per_million"):
            value = self.prices[model].get(field)
            if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
                raise GMIError(f"invalid {field} for {model!r}")
        if type(max_tokens) is not int or max_tokens <= 0:
            raise ValueError("max_tokens must be a positive integer")
        unbounded = {"max_tokens", "max_completion_tokens", "n", "tools", "plugins", "best_of"} & set(extra or {})
        if unbounded:
            raise ValueError(f"extra fields could break the cost bound: {sorted(unbounded)}")
        payload = {**(extra or {}), "model": model, "messages": messages,
                   token_field: max_tokens, "stream": False}
        if temperature is not None:
            payload["temperature"] = temperature
        body = json.dumps(payload, ensure_ascii=False).encode()
        # A token covers at least one byte in the usual tokenizers. The margin covers chat templates.
        worst = self._cost(model, len(body) + 1024, max_tokens)
        headers = {"Authorization": f"Bearer {self._key}", "Content-Type": "application/json",
                   "Accept": "application/json", "User-Agent": "gmi-eval/0.1"}

        for attempt in range(1, self.max_attempts + 1):
            base = {"attempt_id": uuid.uuid4().hex, "run_id": run_id, "attempt": attempt,
                    "model_requested": model}
            self.ledger.reserve({**base, "event": "reserved", "utc": _now(), "cost_usd": worst})
            started = time.monotonic()
            try:
                status, reply_headers, raw = self.transport(self.url, body, headers, self.timeout)
            except Exception as error:
                # It may have been billed, so do not retry and keep the worst case booked.
                self.ledger.settle({**base, "event": "unknown_outcome", "utc": _now(),
                                    "cost_usd": worst, "error": type(error).__name__})
                raise GMIError(f"request outcome unknown ({type(error).__name__}); not retried") from None
            latency = round(time.monotonic() - started, 3)
            lowered = {k.lower(): v for k, v in reply_headers.items()}
            base.update(http_status=status, latency_s=latency,
                        request_id=lowered.get("x-request-id"))

            if status != 200:
                self.ledger.settle({**base, "event": "http_error", "utc": _now(),
                                    "cost_usd": 0 if status in NOT_BILLED else worst})
                if status in RETRYABLE and attempt < self.max_attempts:
                    try:
                        wait = float(lowered.get("retry-after", ""))
                    except ValueError:
                        wait = 2 ** attempt
                    self.sleep(min(max(wait, 0), 60) if math.isfinite(wait) else 2 ** attempt)
                    continue
                detail = raw.decode("utf-8", "replace").replace(self._key, "[key]")[:300]
                raise GMIError(f"HTTP {status}: {detail}")

            try:
                data = json.loads(raw)
                choice = data["choices"][0]
                text = choice["message"]["content"]
            except (ValueError, KeyError, IndexError, TypeError, RecursionError):
                data, choice, text = {}, {}, None
            usage = data.get("usage") if isinstance(data, dict) else None
            usage = usage if isinstance(usage, dict) else {}
            tokens_in, tokens_out = _count(usage.get("prompt_tokens")), _count(usage.get("completion_tokens"))
            total = _count(usage.get("total_tokens"))
            if total is not None and tokens_in is not None and tokens_out is not None:
                tokens_out = max(tokens_out, total - tokens_in)  # some APIs count reasoning only in the total
            known = bool(tokens_in) and tokens_out is not None
            cost = self._cost(model, tokens_in, tokens_out) if known else worst
            result = {"text": text, "finish_reason": choice.get("finish_reason"),
                      "model_returned": data.get("model"), "response_id": data.get("id"),
                      "prompt_tokens": tokens_in, "completion_tokens": tokens_out,
                      "cost_usd_estimate": cost, "usage_reported": known}
            self.ledger.settle({**base, "event": "completed", "utc": _now(), "cost_usd": cost,
                                **{k: v for k, v in result.items() if k not in ("text", "cost_usd_estimate")}})
            if not isinstance(text, str) or not text.strip():
                raise GMIError(f"no text in reply (finish_reason={result['finish_reason']})",
                               {**result, "latency_s": latency, "request_id": base["request_id"]})
            return {**result, "latency_s": latency, "request_id": base["request_id"]}
        raise AssertionError("unreachable")


def load_prices(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))["models"]
