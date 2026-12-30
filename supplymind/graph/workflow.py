from langgraph.graph import END, StateGraph

from .nodes import Nodes
from .router import after_execution, after_sql
from .state import GraphState


def build_graph(db, library, saver):
    nodes = Nodes(db, library)
    g = StateGraph(GraphState)
    for name in (
        "supervisor",
        "generate",
        "approve",
        "execute",
        "retrieve",
        "analyze",
        "report",
    ):
        g.add_node(name, getattr(nodes, name))
    g.set_entry_point("supervisor")
    g.add_conditional_edges(
        "supervisor", lambda s: "retrieve" if s["route"] == "rag" else "generate"
    )
    g.add_conditional_edges("generate", lambda s: after_sql(s, "approve"))
    g.add_conditional_edges("approve", lambda s: "execute" if s["approved"] else END)
    g.add_conditional_edges("execute", after_execution)
    g.add_edge("analyze", "report")
    g.add_edge("report", END)
    g.add_edge("retrieve", END)
    return g.compile(checkpointer=saver)
