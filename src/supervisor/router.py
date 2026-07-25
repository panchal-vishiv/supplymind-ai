from langchain_core.messages import HumanMessage, SystemMessage

from src.llm.client import llm
from .prompts import SYSTEM_PROMPT


class SupervisorRouter:
    """
    Uses the LLM to decide which agent should handle a user query.
    """

    def __init__(self):
        self.llm = llm

    def route(self, query: str) -> str:
        response = self.llm.invoke(
            [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=query),
            ]
        )

        decision = response.content.strip().lower()

        if decision not in ("sql", "rag"):
            return "rag"

        return decision
