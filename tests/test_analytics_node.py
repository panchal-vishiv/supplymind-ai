from supplymind.graph.nodes import Nodes


def test_analyze(monkeypatch):
    monkeypatch.setattr(
        "supplymind.graph.nodes.AnalyticsAgent.run",
        lambda self, q, sql, rows, n: {"analysis": f"{n} results"},
    )
    assert Nodes(None, None).analyze(
        {"question": "Sales", "sql": "query", "results": [{}]}
    ) == {"analysis": "1 results"}
