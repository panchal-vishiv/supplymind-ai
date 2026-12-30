import pytest

from supplymind.graph.nodes import Nodes


def test_requires_approval():
    with pytest.raises(PermissionError):
        Nodes(None, None).execute({"approved": False})
