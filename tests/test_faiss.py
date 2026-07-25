from src.storage.vector.faiss_client import VectorStore

store = VectorStore()

store.reset()

store.add_documents(
    documents=[
        "Apple manufactures iPhones",
        "Nike manufactures shoes",
        "Samsung manufactures smartphones",
    ],
    metadatas=[
        {"type": "company"},
        {"type": "company"},
        {"type": "company"},
    ],
    ids=[
        "1",
        "2",
        "3",
    ],
)

print(store.get_count())

results = store.search(
    "phone company",
    2,
)

print(results)