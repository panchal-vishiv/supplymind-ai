from src.storage.vector.faiss_client import OmniSupplyVectorStore

store = OmniSupplyVectorStore()

print(store.get_stats())

print(store.search_all("smartphone"))