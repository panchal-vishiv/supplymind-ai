from src.graph.nodes import report_node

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
    "results": None,
    "row_count": 5,
    "analysis": """
1. KPIs
Top 5 selling products

2. Trends
Top 3 products contribute most sales.

3. Business Insights
Sales are concentrated among a few products.

4. Recommendations
Diversify product portfolio.
""",
    "report": None,
    "answer": None,
    "success": True,
    "error": None,
}

result = report_node(state)

print(result)
