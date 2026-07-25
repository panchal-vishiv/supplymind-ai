"""
Simple Orchestrator for SupplyMind AI.
Routes user requests to the appropriate agent.
"""

from src.llm.client import llm
from src.agents.sql.agent import SQLAgent
from src.agents.rag.agent import RAGAgent
from src.supervisor.router import SupervisorRouter
from src.agents.report.agent import ReportAgent
from src.agents.analytics.agent import AnalyticsAgent


class Orchestrator:
    def __init__(self):
        self.router = SupervisorRouter()
        self.sql_agent = SQLAgent(llm)
        self.rag_agent = RAGAgent()
        self.analytics_agent = AnalyticsAgent()
        self.report_agent = ReportAgent()

    def run(self, question: str):
        route = self.router.route(question)

        print(f"[Supervisor] Route: {route}")

        if route == "sql":
            return self.sql_agent.run(question)

        elif route == "rag":
            return self.rag_agent.run(question)

        elif route == "analytics_report":

            sql_response = self.sql_agent.run(question)

            if not sql_response["success"]:
                return sql_response

            analytics_response = self.analytics_agent.run(
                question=question,
                sql=sql_response["sql"],
                results=sql_response["results"],
                row_count=sql_response["row_count"],
            )

            if not analytics_response["success"]:
                return analytics_response

            report_response = self.report_agent.run(
                question=question,
                sql=sql_response["sql"],
                results=analytics_response["analysis"],
                row_count=sql_response["row_count"],
            )

            return report_response

        return {
            "success": False,
            "error": f"Unknown route: {route}"
        }
