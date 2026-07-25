from src.agents.sql.validator import SQLValidator

queries = [
    "SELECT * FROM orders LIMIT 5",
    "WITH sales AS (SELECT * FROM orders) SELECT * FROM sales",
    "DELETE FROM orders",
    "DROP TABLE inventory",
    "SELECT * FROM orders; DROP TABLE orders",
]

for query in queries:
    valid, message = SQLValidator.validate(query)
    print(f"\nQuery: {query}")
    print(f"Valid: {valid}")
    print(f"Message: {message}")
