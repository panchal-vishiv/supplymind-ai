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

        response = {
            "success": True,
            "agent": route,
        }

        if route == "sql":
            response.update(
                {
                    "sql": state["sql"],
                    "results": state["results"],
                    "row_count": state["row_count"],
                }
            )

        elif route == "rag":
            response.update(
                {
                    "answer": state["answer"],
                }
            )

        elif route == "analytics_report":
            response.update(
                {
                    "agent": "report",
                    "report": state["report"],
                }
            )

        else:
            return {
                "success": False,
                "error": f"Unknown route: {route}",
            }

        return response
