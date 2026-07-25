from src.agents.sql.executor import SQLExecutor

executor = SQLExecutor()

query = """
SELECT
    region,
    SUM(sale_price) AS revenue
FROM orders
GROUP BY region
ORDER BY revenue DESC;
"""

rows = executor.execute(query)

for row in rows:
    print(row)
