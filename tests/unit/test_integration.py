from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from supplymind.agents.rag.retriever import fuse
from supplymind.agents.sql.validator import SQLValidator
from supplymind.api.main import app
from supplymind.llm.client import llm


def model(monkeypatch, *answers):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    it = iter(answers)
    monkeypatch.setattr(llm, "invoke", lambda *a: SimpleNamespace(content=next(it)))


def decision(r, yes=True):
    return {"approve": yes, "approval_id": r["approval_id"], "run_id": r["run_id"]}


def test_resume(monkeypatch):
    model(
        monkeypatch,
        "sql",
        "SELECT missing FROM orders",
        "SELECT COUNT(DISTINCT order_id) AS n FROM orders",
    )
    with TestClient(app) as client:
        pending = client.post("/query", json={"question": "Count orders"}).json()
    with TestClient(app) as client:
        corrected = client.post("/approval", json=decision(pending)).json()
        assert corrected["attempt"] == 2
        assert client.post("/approval", json=decision(pending)).status_code == 409
        assert client.post("/approval", json=decision(corrected)).json()["results"] == [
            {"n": 65752}
        ]
        assert client.post("/approval", json=decision(corrected)).status_code == 409


def test_rejection(monkeypatch):
    model(monkeypatch, "sql", "SELECT quantity FROM orders")
    with TestClient(app) as client:
        monkeypatch.setattr(
            app.state.db, "execute", lambda *_: pytest.fail("Rejected SQL ran")
        )
        pending = client.post("/query", json={"question": "Units"}).json()
        assert not client.post("/approval", json=decision(pending, False)).json()[
            "success"
        ]


def test_report(monkeypatch):
    model(
        monkeypatch,
        "analytics_report",
        "SELECT SUM(quantity) FROM orders",
        "Units sold",
        '{"executive_summary":"Sales","risks":[],"recommendations":[],"key_findings":[],"business_insights":[]}',
    )
    with TestClient(app) as client:
        pending = client.post("/query", json={"question": "Report"}).json()
        assert (
            client.post("/approval", json=decision(pending)).json()["report"][
                "executive_summary"
            ]
            == "Sales"
        )


@pytest.mark.parametrize(
    "q",
    [
        "DROP TABLE orders",
        "SELECT * FROM orders;DELETE FROM orders",
        "SELECT * FROM private",
        "SELECT * INTO temp FROM orders",
        "SELECT pg_sleep(5) FROM orders",
        "WITH t AS (DELETE FROM orders RETURNING *) SELECT * FROM t",
    ],
)
def test_validation(q):
    assert not SQLValidator.validate(q)[0]


def test_fusion():
    assert fuse([1, 2, 3], [2, 4])[0] == 2


def test_library_and_citations(monkeypatch):
    from pathlib import Path

    from langchain_core.documents import Document

    model(monkeypatch, "rag", "Stock buffer [1]")
    with TestClient(app) as client:
        pdf = next(Path("data/documents").rglob("Operations.pdf")).read_bytes()
        assert (
            client.post("/documents", files={"file": ("demo.pdf", pdf)}).status_code
            == 201
        )
        assert (
            client.post(
                "/documents", files={"file": ("bad.pdf", b"invalid")}
            ).status_code
            == 400
        )
        assert (
            client.post(
                "/documents", files={"file": ("../escape.pdf", pdf)}
            ).status_code
            == 400
        )
        meta = {"source": "demo.pdf", "page": 1}
        monkeypatch.setattr(
            app.state.library,
            "retrieve",
            lambda q: [Document(page_content="Safety stock", metadata=meta)],
        )
        assert client.post("/query", json={"question": "Define safety stock"}).json()[
            "sources"
        ] == [meta]
        assert client.delete("/documents/demo.pdf").is_success
        assert not any(f["editable"] for f in client.get("/documents").json())


def test_dashboard():
    with TestClient(app) as client:
        data = client.get("/dashboard").json()
        assert data["totals"]["units"] == 384079
        assert len(data["months"]) == 12
        assert client.post("/query", json={"question": " "}).status_code == 422


def test_correctness():
    from evaluations.run import matches

    assert matches([{"Revenue": 12.003}], [{"x": 12}])
    assert not matches([{"Revenue": 13}], [{"x": 12}])


def test_hybrid(monkeypatch):
    import numpy as np
    from langchain_core.documents import Document

    from supplymind.agents.rag.retriever import RAGRetriever

    lib = RAGRetriever()
    lib.ready = True
    lib.encoder = SimpleNamespace(encode=lambda *a, **kw: None)
    lib.docs = [Document(page_content=x) for x in ("a", "b", "c")]
    lib.dense = SimpleNamespace(search=lambda *a: (None, np.array([[0, 1, 2]])))
    lib.bm25 = SimpleNamespace(get_scores=lambda _: np.array([0, 1, 0]))
    lib.reranker = SimpleNamespace(
        predict=lambda pairs: [int(d == "c") for _, d in pairs]
    )
    assert [
        lib.retrieve("q", 1, m)[0].page_content for m in ("dense", "hybrid", "rerank")
    ] == ["a", "b", "c"]


def test_cross_origin():
    with TestClient(app) as client:
        assert (
            client.post(
                "/query",
                json={"question": "Test"},
                headers={"Origin": "https://other.example"},
            ).status_code
            == 403
        )
