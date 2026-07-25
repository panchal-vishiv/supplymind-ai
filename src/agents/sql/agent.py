from langchain_core.language_models.chat_models import BaseChatModel

from .context import ContextBuilder
from .generator import SQLGenerator
from .validator import SQLValidator


class SQLAgent:
    """
    SQL Agent responsible only for SQL generation and validation.
    """

    def __init__(self, llm: BaseChatModel):
        self.context_builder = ContextBuilder()
        self.generator = SQLGenerator(llm)

    def run(self, question: str) -> dict:

        schema = self.context_builder.build()

        sql = self.generator.generate(
            question=question,
            schema=schema,
        )

        if not sql or sql == "SCHEMA_ERROR":
            return {
                "success": False,
                "error": (
                    "The requested information cannot be answered "
                    "using the current database schema."
                ),
                "sql": None,
            }

        valid, message = SQLValidator.validate(sql)

        if not valid:
            return {
                "success": False,
                "error": message,
                "sql": sql,
            }

        return {
            "success": True,
            "sql": sql,
        }