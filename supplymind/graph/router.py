from langgraph.graph import END


def after_sql(state, next_node):
    if state.get("error"):
        return "generate" if state["attempts"] < 2 else END
    return next_node


def after_execution(state):
    return after_sql(state, "analyze" if state["route"] == "analytics_report" else END)
