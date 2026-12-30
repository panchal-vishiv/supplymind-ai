from typing import Any, TypedDict


class GraphState(TypedDict, total=False):
    question: str
    context: str
    route: str
    sql: str
    attempts: int
    error: str
    approved: bool
    results: list[dict[str, Any]]
    analysis: str
    report: dict
    answer: str
    sources: list[dict]
