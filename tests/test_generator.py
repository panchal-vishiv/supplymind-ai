from src.agents.rag.retriever import RAGRetriever
from src.agents.rag.generator import RAGGenerator

question = "What is supply chain management?"

retriever = RAGRetriever()
generator = RAGGenerator()

documents = retriever.retrieve(question)

answer = generator.generate(
    question=question,
    documents=documents,
)

print(answer)