from src.graph.workflow import SupplyMindGraph

graph = SupplyMindGraph()

questions = [
    "Show top 5 selling products",
    "Explain EOQ",
    "Generate a sales report",
]

for question in questions:
    print("=" * 80)
    print("Question:", question)

    response = graph.run(question)

    print(response)
