from sqlalchemy import inspect

from src.storage.sql.database import DatabaseClient


class SchemaLoader:
    """
    Dynamically loads PostgreSQL schema.
    """

    def __init__(self):

        self.db = DatabaseClient()

        self.inspector = inspect(self.db.engine)

    def get_tables(self) -> list[str]:
        """
        Return all user tables.
        """

        return self.inspector.get_table_names()

    def get_columns(
        self,
        table_name: str,
    ) -> list[dict]:
        """
        Return column metadata.
        """

        return self.inspector.get_columns(table_name)

    def get_schema_text(self) -> str:
        """
        Return schema formatted for LLM prompts.
        """

        schema = []

        for table in self.get_tables():

            schema.append(f"Table: {table}")

            for column in self.get_columns(table):

                schema.append(
                    f"  {column['name']} ({column['type']})"
                )

            schema.append("")

        return "\n".join(schema)
