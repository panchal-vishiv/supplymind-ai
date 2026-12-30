from langgraph.graph import END

from supplymind.graph.router import after_sql


def test_repair_budget():
    assert after_sql({"error": "invalid", "attempts": 1}, "approve") == "generate"
    assert after_sql({"error": "invalid", "attempts": 2}, "approve") == END
