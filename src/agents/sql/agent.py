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
        """
        Generate and validate SQL from a natural language question.
        """

        try:
            schema = self.context_builder.build()

            sql = self.generator.generate(
                question=question,
                schema=schema,
            )

            if not sql or sql == "SCHEMA_ERROR":
                return {
                    "success": False,
                    "sql": None,
                    "error": (
                        "The requested information cannot be answered "
                        "using the current database schema."
                    ),
                }

            valid, message = SQLValidator.validate(sql)

            if not valid:
                return {
                    "success": False,
                    "sql": sql,
                    "error": message,
                }

            return {
                "success": True,
                "sql": sql,
                "error": None,
            }

        except Exception as e:
            return {
                "success": False,
                "sql": None,
                "error": str(e),
            }
