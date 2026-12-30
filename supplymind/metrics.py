"""Local telemetry with no prompts, answers, SQL or credentials."""

import json
import os
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from time import perf_counter

import numpy as np
from langchain_core.callbacks import BaseCallbackHandler

_recent = deque(maxlen=200)
_lock = Lock()


class Trace(BaseCallbackHandler):
    def __init__(self):
        self.start = perf_counter()
        self.calls = 0
        self.tokens = 0
        self.missing = False

    def on_llm_end(self, response, **kwargs):
        self.calls += 1
        message = getattr(response.generations[0][0], "message", None)
        usage = getattr(message, "usage_metadata", None) or (
            response.llm_output or {}
        ).get("token_usage", {})
        if "total_tokens" in usage:
            self.tokens += usage["total_tokens"]
        else:
            self.missing = True

    def finish(self, status, route):
        with _lock:
            _recent.append(
                dict(
                    at=datetime.now(timezone.utc).isoformat(),
                    status=status,
                    route=route,
                    ms=round((perf_counter() - self.start) * 1000, 1),
                    tokens=None if self.missing else self.tokens,
                    calls=self.calls,
                )
            )


def dashboard():
    with _lock:
        rows = list(_recent)
    times = [r["ms"] for r in rows]
    runs = []
    for file in sorted(Path(".runtime/scores").glob("*.json")):
        result = json.loads(file.read_text())
        result.pop("cases", None)
        runs.append(result)
    return {
        "demo": os.getenv("SUPPLYMIND_DEMO") == "1",
        "runs": runs,
        "recent": rows[::-1][:10],
        "count": len(rows),
        "timing": np.percentile(times, [50, 95]).round(1).tolist()
        if times
        else [None, None],
        "tokens": sum(r["tokens"] for r in rows)
        if rows and all(r["tokens"] is not None for r in rows)
        else None,
    }
