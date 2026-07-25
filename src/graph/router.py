from src.graph.state import GraphState


def route_after_supervisor(state: GraphState) -> str:
    route = state.get("route")

    if route == "sql":
        return "sql"

    if route == "rag":
        return "rag"

    if route == "analytics_report":
        return "analytics_report"

    return "rag"


def route_after_sql(state: GraphState) -> str:
    """
    Decide whether to continue after SQL execution.
    """

    if state["success"]:
        return "analytics"

    return "end"


def route_after_approval(state: GraphState) -> str:
    if state["approval"]:
        return "approved"

    return "rejected"
