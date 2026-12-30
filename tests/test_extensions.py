import json
import pytest
from fastapi.testclient import TestClient
from supplymind.api.main import app
from evaluations.retrieval import score


def test_scores():
    assert score([4, 4, 1, 3], [1, 2])["recall"] == 0.5
    assert score([4, 4, 1, 3], [1, 2])["mrr"] == 0.5
    assert score([1, 2], [1, 2])["ndcg"] == pytest.approx(1)
    assert score([], [3])["ndcg"] == 0


def test_followup(monkeypatch):
    monkeypatch.setenv("SUPPLYMIND_DEMO", "1")
    with TestClient(app) as c:
        response = c.post(
            "/query/stream",
            json={"question": "Now top 2", "context": "Top 5 products by revenue"},
        )
        pending = json.loads(response.text.splitlines()[-1])["result"]
        assert pending["sql"].endswith("LIMIT 2")
        decision = {k: pending[k] for k in ("run_id", "approval_id")}
        assert (
            c.post("/approval", json={**decision, "approve": True}).json()["row_count"]
            == 2
        )
        result = c.post("/query/stream", json={"question": "Now top 2"})
        assert json.loads(result.text.splitlines()[-1])["result"]["agent"] == "rag"
