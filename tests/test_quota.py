import asyncio
import json
from unittest.mock import AsyncMock

import httpx
from openai import RateLimitError

from evaluations.run import save_progress, with_quota


def test_rate_limit(monkeypatch):
    sleep = AsyncMock()
    monkeypatch.setattr(asyncio, "sleep", sleep)
    response = httpx.Response(
        429,
        request=httpx.Request("POST", "https://example.com"),
        headers={"Retry-After": "6"},
    )
    error = RateLimitError("Please try again in 2.0625s.", response=response, body=None)
    call = AsyncMock(side_effect=[error, "ok"])
    assert asyncio.run(with_quota(call)) == "ok"
    sleep.assert_awaited_once_with(7)
    assert call.await_count == 2


def test_save(tmp_path):
    file = tmp_path / "progress.json"
    state = {"dense-0": {"answer": "text", "row": {"ContextPrecision": 0.9}}}
    save_progress(file, state)
    assert json.loads(file.read_text()) == state
