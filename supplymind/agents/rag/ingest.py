"""Warm the PDF embedding cache before starting the API."""

from .retriever import RAGRetriever


def ingest():
    index = RAGRetriever()
    index.index()
    print(f"Indexed {len(index.docs)} chunks")


if __name__ == "__main__":
    ingest()
