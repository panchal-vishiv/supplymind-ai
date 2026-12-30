from types import SimpleNamespace
from supplymind.metrics import Trace, dashboard


def test_token_usage():
    trace = Trace()
    msg = SimpleNamespace(usage_metadata={"total_tokens": 42})
    trace.on_llm_end(SimpleNamespace(generations=[[SimpleNamespace(message=msg)]]))
    trace.finish("Completed", "rag")
    assert dashboard()["recent"][0]["tokens"] == 42


def test_no_prompt_in_trace():
    trace = Trace()
    trace.finish("Failed", "Workflow")
    assert set(dashboard()["recent"][0]) == {
        "at",
        "status",
        "route",
        "ms",
        "calls",
        "tokens",
    }
