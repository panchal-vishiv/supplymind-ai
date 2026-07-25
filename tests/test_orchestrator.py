from src.supervisor.orchestrator import Orchestrator

orchestrator = Orchestrator()

questions = [
    "Show top 5 selling products",
    "Explain EOQ",
    "Generate a sales report",
    "Analyze inventory performance",
    "Supplier performance report",
    "Executive summary of delayed shipments",
]

for question in questions:
    print("=" * 80)
    print(f"Question: {question}\n")

    response = orchestrator.run(question)

    print(response)
    print()