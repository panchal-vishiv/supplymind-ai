from langchain_core.messages import HumanMessage, SystemMessage

from supplymind.llm.client import llm
from .prompts import SYSTEM_PROMPT


class SupervisorRouter:
    """
    Uses an LLM to determine which workflow should handle a user query.
    """

    VALID_ROUTES = {
        "sql",
        "rag",
        "analytics_report",
    }

    def __init__(self):
        self.llm = llm

    def route(self, query: str) -> str:
        """
        Returns one of:
            sql
            rag
            analytics_report
        """

        response = self.llm.invoke(
            [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=query),
            ]
        )

        decision = response.content.strip().lower()

        print(f"[LLM Decision] {decision}")

        if decision not in self.VALID_ROUTES:
            print(
                f"[Warning] Unknown route '{decision}'. Falling back to 'rag'."
            )
            return "rag"

        return decision