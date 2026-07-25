"""
Simple Orchestrator for SupplyMind AI.
Routes user requests to the appropriate agent.
"""

from src.llm.client import llm
from src.agents.sql.agent import SQLAgent
from src.agents.rag.agent import RAGAgent
from src.supervisor.router import SupervisorRouter


class Orchestrator:
    def __init__(self):
        self.router = SupervisorRouter()
        self.sql_agent = SQLAgent(llm)
        self.rag_agent = RAGAgent()

    def run(self, query: str):
        agent = self.router.route(query)

        if agent == "sql":
            return self.sql_agent.run(question=query)

        return self.rag_agent.run(query)