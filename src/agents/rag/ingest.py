from pathlib import Path

from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter


DOCUMENTS_DIR = Path("data/documents")
FAISS_DIR = Path("data/faiss")

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def ingest() -> None:
    print("Loading documents...")

    loader = PyPDFDirectoryLoader(str(DOCUMENTS_DIR))
    documents = loader.load()

    print(f"Loaded {len(documents)} pages")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    )

    chunks = splitter.split_documents(documents)

    print(f"Created {len(chunks)} chunks")

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )

    vectorstore = FAISS.from_documents(
        documents=chunks,
        embedding=embeddings,
    )

    FAISS_DIR.mkdir(parents=True, exist_ok=True)

    vectorstore.save_local(str(FAISS_DIR))

    print(f"Saved FAISS index to: {FAISS_DIR.resolve()}")
    print("Done.")


if __name__ == "__main__":
    ingest()
