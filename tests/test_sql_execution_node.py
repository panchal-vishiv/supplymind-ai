from src.graph.nodes import sql_execution_node

state = {
    "question": "Show top 5 selling products",
    "route": "sql",
    "approval": True,
    "sql": """
SELECT
    product_id,
    SUM(quantity) AS total_quantity_sold
FROM orders
GROUP BY product_id
ORDER BY total_quantity_sold DESC
LIMIT 5;
""",
    "results": None,
    "row_count": 0,
    "analysis": None,
    "report": None,
    "answer": None,
    "success": True,
    "error": None,
}

result = sql_execution_node(state)

print(result)
