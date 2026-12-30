import pytest
from langgraph.checkpoint.memory import InMemorySaver

from supplymind.supervisor.orchestrator import Orchestrator, StaleApproval


def test_unknown_run():
    with pytest.raises(StaleApproval):
        Orchestrator(None, None, InMemorySaver()).resume("missing", "missing", True)
