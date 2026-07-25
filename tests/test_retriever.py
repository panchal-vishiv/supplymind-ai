from src.agents.rag.retriever import RAGRetriever

retriever = RAGRetriever()

documents = retriever.retrieve(
    "What is supply chain management?",
    k=3,
)

for i, doc in enumerate(documents, start=1):
    print("=" * 80)
    print(f"Document {i}")
    print("=" * 80)
    print(doc.page_content[:1000])
    print()
    print(doc.metadata)
    print()
