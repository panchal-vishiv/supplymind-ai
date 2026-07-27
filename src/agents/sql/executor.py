from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from src.storage.sql.database import DatabaseClient


class SQLExecutor:
    """
    Executes validated SQL queries.
    """

    def __init__(self):
        self.db = DatabaseClient()

    def execute(self, query: str) -> list[dict]:
        """
        Execute a validated SQL query.
        """

        if not query:
            raise ValueError("SQL query cannot be empty.")

        try:
            with self.db.engine.connect() as conn:

                result = conn.execute(text(query))

                return [dict(row._mapping) for row in result]

        except SQLAlchemyError as e:
            raise RuntimeError(f"Database execution failed: {e}") from e

        except Exception as e:
            raise RuntimeError(f"Unexpected database error: {e}") from e
