from src.llm.client import llm
from src.agents.sql.agent import SQLAgent

agent = SQLAgent(llm)

questions = [
    "Show total sales by region",
    "Top 10 products by revenue",
    "Show inventory with stock below reorder level",
    "Total freight cost by carrier",
]

for question in questions:
    print("=" * 100)
    print("Question:", question)

    response = agent.run(question)

    print("\nGenerated SQL:")
    print(response["sql"])

    print("\nSuccess:", response["success"])

    if response["success"]:
        print("Rows:", response["row_count"])
        for row in response["results"][:5]:
            print(row)
    else:
        print(response["error"])
