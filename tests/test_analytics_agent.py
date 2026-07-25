from src.agents.analytics.agent import AnalyticsAgent


agent = AnalyticsAgent()

response = agent.run(
    question="Analyze sales performance",
    sql="""
SELECT
    category,
    SUM(sale_price) AS total_sales,
    SUM(profit) AS total_profit
FROM orders
GROUP BY category;
""",
    row_count=3,
    results=[
        {
            "category": "Electronics",
            "total_sales": 120000,
            "total_profit": 25000,
        },
        {
            "category": "Furniture",
            "total_sales": 85000,
            "total_profit": 12000,
        },
        {
            "category": "Clothing",
            "total_sales": 45000,
            "total_profit": 8000,
        },
    ],
)

print(response)
