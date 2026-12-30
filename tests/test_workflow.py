from langgraph.graph import END

from supplymind.graph.router import after_execution


def test_only_reports_continue():
    assert after_execution({"route": "sql"}) == END
    assert after_execution({"route": "analytics_report"}) == "analyze"
