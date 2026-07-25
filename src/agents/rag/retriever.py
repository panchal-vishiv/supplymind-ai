from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings


FAISS_DIR = Path("data/faiss")

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


class RAGRetriever:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )

        self.vectorstore = FAISS.load_local(
            folder_path=str(FAISS_DIR),
            embeddings=self.embeddings,
            allow_dangerous_deserialization=True,
        )

    def retrieve(
        self,
        query: str,
        k: int = 5,
    ):
        return self.vectorstore.similarity_search(
            query=query,
            k=k,
        )
