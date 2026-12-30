import pytest

from supplymind.graph.nodes import Nodes


@pytest.mark.parametrize("choice", [False, True])
def test_decision(monkeypatch, choice):
    monkeypatch.setattr("supplymind.graph.nodes.interrupt", lambda preview: choice)
    assert (
        Nodes(None, None).approve({"sql": "query", "attempts": 1})["approved"] is choice
    )
