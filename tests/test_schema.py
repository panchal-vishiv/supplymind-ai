from src.agents.sql.schema import SchemaLoader

loader = SchemaLoader()

print(loader.get_tables())

print("=" * 80)

print(loader.get_schema_text())