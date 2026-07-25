from typing import Dict, Any

from .retriever import RAGRetriever
from .generator import RAGGenerator


class RAGAgent:
    def __init__(self):
        self.retriever = RAGRetriever()
        self.generator = RAGGenerator()

    def run(
        self,
        question: str,
        context: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        context = context or {}

        documents = self.retriever.retrieve(question)

        answer = self.generator.generate(
            question=question,
            documents=documents,
        )

        sources = [
            {
                "source": doc.metadata.get("source", ""),
                "page": doc.metadata.get("page", ""),
            }
            for doc in documents
        ]

        return {
            "success": True,
            "agent": "rag",
            "question": question,
            "answer": answer,
            "sources": sources,
        }
