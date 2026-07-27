from typing import Any, Dict, List, Optional
from typing_extensions import TypedDict


class GraphState(TypedDict):
    """
    Shared state passed between all LangGraph nodes.
    """

 # User Input
    question: str

    # Supervisor
    route: Optional[str]

    # SQL Agent
    sql: Optional[str]
    results: Optional[List[Dict[str, Any]]]
    row_count: int

    # Human Approval
    approval: Optional[bool]

    # Analytics Agent
    analysis: Optional[str]

    # Report Agent
    report: Optional[str]

    # RAG Agent
    answer: Optional[str]

    # Workflow
    current_node: Optional[str]

    # Common Status
    success: bool
    error: Optional[str]