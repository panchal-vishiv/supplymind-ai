from src.storage.sql.database import DatabaseClient

db = DatabaseClient()

print(db.get_table_counts())

db.close()