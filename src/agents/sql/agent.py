from langchain_core.language_models.chat_models import BaseChatModel

from .context import ContextBuilder
from .executor import SQLExecutor
from .generator import SQLGenerator
from .validator import SQLValidator


class SQLAgent:
    """
    SQL Agent for converting natural language to SQL and executing it.
    """

    def __init__(self, llm: BaseChatModel):
        self.context_builder = ContextBuilder()
        self.generator = SQLGenerator(llm)
        self.executor = SQLExecutor()

    def run(self, question: str) -> dict:

        schema = self.context_builder.build()

        sql = self.generator.generate(
            question=question,
            schema=schema,
        )
        
        if sql.strip() == "SCHEMA_ERROR":
            return {
                "success": False,
                "error": (
                    "The requested information cannot be answered "
                    "using the current database schema."
                ),
                "sql": None,
                "results": [],
            }

        valid, message = SQLValidator.validate(sql)
        
        if not valid:
            return {
                "success": False,
                "error": message,
                "sql": sql,
                "results": [],
            }

        results = self.executor.execute(sql)

        return {
            "success": True,
            "sql": sql,
            "results": results,
            "row_count": len(results),
        }
