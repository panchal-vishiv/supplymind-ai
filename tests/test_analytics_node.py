from src.graph.nodes import analytics_node

state = {
    "question": "Generate a sales report",
    "route": "analytics_report",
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
    "results": [
        {"product_id": "1014", "total_quantity_sold": 30074},
        {"product_id": "365", "total_quantity_sold": 28552},
        {"product_id": "502", "total_quantity_sold": 26493},
        {"product_id": "627", "total_quantity_sold": 13432},
        {"product_id": "191", "total_quantity_sold": 13047},
    ],
    "row_count": 5,
    "analysis": None,
    "report": None,
    "answer": None,
    "success": True,
    "error": None,
}

result = analytics_node(state)

print(result)
