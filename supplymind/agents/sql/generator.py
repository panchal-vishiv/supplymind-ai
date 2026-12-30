import logging

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from .prompts import SYSTEM_PROMPT, PromptBuilder

logger = logging.getLogger(__name__)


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
        dialect: str = "PostgreSQL",
    ) -> str:

        try:
            prompt = PromptBuilder.build(
                schema=schema,
                question=question,
            )

            logger.debug("SQL Prompt:\n%s", prompt)

            response = self.llm.invoke(
                [
                    SystemMessage(content=SYSTEM_PROMPT.replace("PostgreSQL", dialect)),
                    HumanMessage(content=prompt.replace("PostgreSQL", dialect)),
                ]
            )

            logger.debug("Raw SQL:\n%s", response.content)

            sql = response.content.strip()

            if sql.startswith(("```sql", "```SQL")):
                sql = sql[6:]
            elif sql.startswith("```"):
                sql = sql[3:]

            sql = sql.removesuffix("```")

            sql = sql.strip()

            logger.debug("Generated SQL:\n%s", sql)

            return sql

        except Exception:
            logger.exception("SQL generation failed.")
            raise
