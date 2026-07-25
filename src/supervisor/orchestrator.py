"""
Orchestrator for SupplyMind AI using LangGraph.
"""

from src.graph.workflow import SupplyMindGraph


class Orchestrator:
    def __init__(self):
        self.workflow = SupplyMindGraph()

    def run(self, question: str):
        state = self.workflow.run(question)

        if not state["success"]:
            return {
                "success": False,
                "error": state["error"],
            }

        route = state["route"]

        if route == "sql":
            return {
                "success": True,
                "agent": "sql",
                "sql": state["sql"],
                "results": state["results"],
                "row_count": state["row_count"],
            }

        elif route == "rag":
            return {
                "success": True,
                "agent": "rag",
                "answer": state["answer"],
            }

        elif route == "analytics_report":
            return {
                "success": True,
                "agent": "report",
                "report": state["report"],
            }

        return {
            "success": False,
            "error": f"Unknown route: {route}",
        }
