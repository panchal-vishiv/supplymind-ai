from src.supervisor.router import SupervisorRouter

router = SupervisorRouter()

queries = [
    "What is supply chain management?",
    "Explain EOQ",
    "Show top 10 products",
    "Average inventory cost by warehouse",
    "How does cross docking work?",
    "List delayed shipments",
]

for query in queries:
    decision = router.route(query)
    print(f"{query} -> {decision}")
