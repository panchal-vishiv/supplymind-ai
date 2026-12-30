from supplymind.graph.nodes import Nodes


def test_bad_report(monkeypatch):
    monkeypatch.setattr(
        "supplymind.graph.nodes.ReportAgent.run", lambda *args: {"success": False}
    )
    assert Nodes(None, None).report(
        {"analysis": "test", "question": "summary", "results": [], "sql": "query"}
    )["error"]
