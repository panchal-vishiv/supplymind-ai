from src.graph.state import GraphState


# -------------------------------------------------------------------
# After Supervisor
# -------------------------------------------------------------------

def route_after_supervisor(state: GraphState) -> str:
    """
    Route after the Supervisor Agent.
    """

    route = state["route"]

    if route == "sql":
        return "sql"

    if route == "analytics_report":
        return "analytics"

    return "rag"


# -------------------------------------------------------------------
# After SQL Generation
# -------------------------------------------------------------------

def route_after_sql_generation(state: GraphState) -> str:
    """
    Continue only if SQL generation succeeded.
    """

    if state["success"]:
        return "approval"

    return "end"


# -------------------------------------------------------------------
# After Human Approval
# -------------------------------------------------------------------

def route_after_approval(state: GraphState) -> str:
    """
    Continue only if the user approved execution.
    """

    if state["approval"]:
        return "execute"

    return "end"


# -------------------------------------------------------------------
# After SQL Execution
# -------------------------------------------------------------------

def route_after_sql_execution(state: GraphState) -> str:
    """
    Decide what happens after SQL execution.
    """

    if not state["success"]:
        return "end"

    if state["route"] == "analytics_report":
        return "analytics"

    return "end"