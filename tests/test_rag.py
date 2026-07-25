from src.agents.rag.agent import RAGAgent

agent = RAGAgent()

response = agent.run(
    "What is supply chain management?"
)

print(response["answer"])

print("\nSources:")
for source in response["sources"]:
    print(source)