from .schema import SchemaLoader


class ContextBuilder:
    """
    Builds schema context for SQL generation.
    """

    def __init__(self):
        self.schema_loader = SchemaLoader()

    def build(self) -> str:
        return self.schema_loader.get_schema_text()

    def get_tables(self) -> list[str]:
        return self.schema_loader.get_tables()

    def get_columns(self, table_name: str) -> list[dict]:
        return self.schema_loader.get_columns(table_name)
