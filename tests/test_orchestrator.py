from src.supervisor.orchestrator import Orchestrator

orchestrator = Orchestrator()

queries = [
    "What is supply chain management?",
    "Explain EOQ",
    "Show top 5 products",
    "List delayed shipments",
]

for query in queries:
    print("=" * 80)
    print(query)
    print("=" * 80)

    response = orchestrator.run(query)

    print(response)
    print()