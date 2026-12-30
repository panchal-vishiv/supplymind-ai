import json

from supplymind.llm.client import llm
from supplymind.agents.report.prompts import SYSTEM_PROMPT, USER_PROMPT


class ReportAgent:
    def __init__(self):
        self.llm = llm

    def run(
        self,
        question: str,
        sql: str,
        results,
        row_count: int,
    ) -> dict:
        """
        Generate a structured executive report.
        """

        prompt = USER_PROMPT.format(
            question=question,
            sql=sql,
            row_count=row_count,
            results=results,
        )

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ]

        try:
            response = self.llm.invoke(messages)

            report = json.loads(response.content)

            return {
                "success": True,
                "agent": "report",
                "report": report,
            }

        except Exception as e:
            return {
                "success": False,
                "agent": "report",
                "error": str(e),
            }
