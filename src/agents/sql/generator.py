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

        logger.debug("Raw SQL:\n%s", repr(response.content))

        sql = response.content.strip()

        for fence in ("```sql", "```SQL", "```"):
            sql = sql.replace(fence, "")

        sql = sql.strip()

        logger.debug("Cleaned SQL:\n%s", repr(sql))

        return sql
