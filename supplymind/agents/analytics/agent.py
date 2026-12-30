from langchain_core.messages import HumanMessage, SystemMessage

from supplymind.llm.client import llm
from .prompts import SYSTEM_PROMPT, USER_PROMPT


class AnalyticsAgent:
    """
    Analyzes SQL query results and generates business insights.
    """

    def __init__(self):
        self.llm = llm

    def run(
        self,
        question: str,
        sql: str,
        results,
        row_count: int,
    ):

        prompt = USER_PROMPT.format(
            question=question,
            sql=sql,
            row_count=row_count,
            results=results,
        )

        response = self.llm.invoke(
            [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=prompt),
            ]
        )

        return {
            "success": True,
            "agent": "analytics",
            "analysis": response.content.strip(),
        }
