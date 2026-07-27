from langgraph.graph import StateGraph, END

from src.graph.state import GraphState

from src.graph.nodes import (
    supervisor_node,
    sql_generation_node,
    approval_node,
    sql_execution_node,
    rag_node,
    analytics_node,
    report_node,
)

from src.graph.router import (
    route_after_supervisor,
    route_after_sql_generation,
    route_after_approval,
    route_after_sql_execution,
)


class SupplyMindGraph:

    def __init__(self):
        workflow = StateGraph(GraphState)

        # --------------------------------------------------
        # Nodes
        # --------------------------------------------------

        workflow.add_node("supervisor", supervisor_node)
        workflow.add_node("sql_generation", sql_generation_node)
        workflow.add_node("approval", approval_node)
        workflow.add_node("sql_execution", sql_execution_node)
        workflow.add_node("rag", rag_node)
        workflow.add_node("analytics", analytics_node)
        workflow.add_node("report", report_node)

        # --------------------------------------------------
        # Entry Point
        # --------------------------------------------------

        workflow.set_entry_point("supervisor")

        # --------------------------------------------------
        # Supervisor Routing
        # --------------------------------------------------

        workflow.add_conditional_edges(
            "supervisor",
            route_after_supervisor,
            {
                "sql": "sql_generation",
                "analytics": "sql_generation",
                "rag": "rag",
            },
        )

        # --------------------------------------------------
        # SQL Generation
        # --------------------------------------------------

        workflow.add_conditional_edges(
            "sql_generation",
            route_after_sql_generation,
            {
                "approval": "approval",
                "end": END,
            },
        )

        # --------------------------------------------------
        # Human Approval
        # --------------------------------------------------

        workflow.add_conditional_edges(
            "approval",
            route_after_approval,
            {
                "execute": "sql_execution",
                "end": END,
            },
        )

        # --------------------------------------------------
        # SQL Execution
        # --------------------------------------------------

        workflow.add_conditional_edges(
            "sql_execution",
            route_after_sql_execution,
            {
                "analytics": "analytics",
                "end": END,
            },
        )

        # --------------------------------------------------
        # Analytics → Report
        # --------------------------------------------------

        workflow.add_edge("analytics", "report")

        # --------------------------------------------------
        # End Nodes
        # --------------------------------------------------

        workflow.add_edge("rag", END)
        workflow.add_edge("report", END)

        self.graph = workflow.compile()

    def run(self, question: str):

        state = {
            "question": question,
            "route": None,
            "approval": None,
            "sql": None,
            "results": None,
            "row_count": 0,
            "analysis": None,
            "report": None,
            "answer": None,
            "success": True,
            "error": None,
        }

        return self.graph.invoke(state)