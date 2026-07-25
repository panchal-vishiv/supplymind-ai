from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from .prompts import SYSTEM_PROMPT, PromptBuilder


class SQLGenerator:
    """
    Generates PostgreSQL SQL from natural language.
    """

    def __init__(self, llm: BaseChatModel):
        self.llm = llm

    def generate(
        self,
        question: str,
        schema: str,
    ) -> str:

        prompt = PromptBuilder.build(
            schema=schema,
            question=question,
        )

        response = self.llm.invoke(
            [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=prompt),
            ]
        )

        print(repr(response.content))

        sql = response.content.strip()

        sql = (
            sql.replace("```sql", "")
            .replace("```", "")
            .strip()
        )

        return sql
