import pickle
from pathlib import Path
from typing import List, Dict, Any, Optional

import faiss
import numpy as np

from .embeddings import EmbeddingService, DocumentPreprocessor


class VectorStore:
    """
    FAISS based vector store.
    """

    def __init__(
        self,
        persist_directory: str = "data/faiss",
        embedding_service: Optional[EmbeddingService] = None,
    ):

        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)

        self.embedding_service = (
            embedding_service
            if embedding_service
            else EmbeddingService()
        )

        self.dimension = self.embedding_service.dimension

        self.index_file = self.persist_directory / "index.faiss"
        self.metadata_file = self.persist_directory / "metadata.pkl"

        if self.index_file.exists():

            self.index = faiss.read_index(
                str(self.index_file)
            )

            with open(self.metadata_file, "rb") as f:
                self.documents = pickle.load(f)

        else:

            self.index = faiss.IndexFlatL2(
                self.dimension
            )

            self.documents = []

    def save(self):

        faiss.write_index(
            self.index,
            str(self.index_file),
        )

        with open(self.metadata_file, "wb") as f:

            pickle.dump(
                self.documents,
                f,
            )

    def add_documents(
        self,
        documents: List[str],
        metadatas: List[Dict[str, Any]],
        ids: List[str],
    ) -> int:

        if not documents:
            return 0

        embeddings = self.embedding_service.embed_batch(
            documents
        )

        vectors = np.asarray(
            embeddings,
            dtype=np.float32,
        )

        self.index.add(vectors)

        for doc, meta, id_ in zip(
            documents,
            metadatas,
            ids,
        ):

            self.documents.append(
                {
                    "id": id_,
                    "document": doc,
                    "metadata": meta,
                }
            )

        self.save()

        return len(documents)

    def search(
        self,
        query: str,
        n_results: int = 5,
    ) -> List[Dict]:

        if self.index.ntotal == 0:
            return []

        embedding = self.embedding_service.embed_text(
            query
        )

        vector = np.asarray(
            [embedding],
            dtype=np.float32,
        )

        distances, indices = self.index.search(
            vector,
            n_results,
        )

        results = []

        for distance, idx in zip(
            distances[0],
            indices[0],
        ):

            if idx == -1:
                continue

            doc = self.documents[idx]

            results.append(
                {
                    "id": doc["id"],
                    "document": doc["document"],
                    "metadata": doc["metadata"],
                    "distance": float(distance),
                }
            )

        return results

    def reset(self):

        self.index = faiss.IndexFlatL2(
            self.dimension
        )

        self.documents = []

        self.save()

    def get_count(self):

        return self.index.ntotal
    
class OmniSupplyVectorStore:
    """
    High-level vector store for OmniSupply.
    """

    def __init__(self, persist_directory: str = "data/faiss"):

        self.store = VectorStore(
            persist_directory=persist_directory
        )

        self.preprocessor = DocumentPreprocessor()

    def index_orders(self, orders: List[Dict]) -> int:

        documents = [
            self.preprocessor.create_order_document(o)
            for o in orders
        ]

        metadata = [
            {
                "type": "order",
                "order_id": o["order_id"],
            }
            for o in orders
        ]

        ids = [
            f"order_{o['order_id']}"
            for o in orders
        ]

        return self.store.add_documents(
            documents,
            metadata,
            ids,
        )

    def index_shipments(self, shipments: List[Dict]) -> int:

        documents = [
            self.preprocessor.create_shipment_document(s)
            for s in shipments
        ]

        metadata = [
            {
                "type": "shipment",
                "shipment_id": s["shipment_id"],
            }
            for s in shipments
        ]

        ids = [
            f"shipment_{s['shipment_id']}"
            for s in shipments
        ]

        return self.store.add_documents(
            documents,
            metadata,
            ids,
        )

    def index_inventory(self, inventory: List[Dict]) -> int:

        documents = [
            self.preprocessor.create_inventory_document(i)
            for i in inventory
        ]

        metadata = [
            {
                "type": "inventory",
                "sku": i["sku"],
            }
            for i in inventory
        ]

        ids = [
            f"inventory_{i['sku']}"
            for i in inventory
        ]

        return self.store.add_documents(
            documents,
            metadata,
            ids,
        )

    def index_transactions(
        self,
        transactions: List[Dict],
    ) -> int:

        documents = [
            self.preprocessor.create_transaction_document(t)
            for t in transactions
        ]

        metadata = [
            {
                "type": "transaction",
                "transaction_id": t["transaction_id"],
            }
            for t in transactions
        ]

        ids = [
            f"txn_{t['transaction_id']}"
            for t in transactions
        ]

        return self.store.add_documents(
            documents,
            metadata,
            ids,
        )

    def index_report(self, report: Dict) -> int:

        return self.store.add_documents(
            [self.preprocessor.create_report_document(report)],
            [{
                "type": "report",
                "report_id": report["report_id"],
            }],
            [
                f"report_{report['report_id']}"
            ],
        )

    def index_alert(self, alert: Dict) -> int:

        return self.store.add_documents(
            [self.preprocessor.create_alert_document(alert)],
            [{
                "type": "alert",
                "alert_id": alert["alert_id"],
            }],
            [
                f"alert_{alert['alert_id']}"
            ],
        )
    
    def search_orders(
        self,
        query: str,
        n_results: int = 5,
    ) -> List[Dict]:

        results = self.store.search(
            query,
            n_results,
        )

        return [
            r for r in results
            if r["metadata"].get("type") == "order"
        ]


    def search_inventory(
        self,
        query: str,
        n_results: int = 5,
    ) -> List[Dict]:

        results = self.store.search(
            query,
            n_results,
        )

        return [
            r for r in results
            if r["metadata"].get("type") == "inventory"
        ]


    def search_reports(
        self,
        query: str,
        n_results: int = 5,
    ) -> List[Dict]:

        results = self.store.search(
            query,
            n_results,
        )

        return [
            r for r in results
            if r["metadata"].get("type") == "report"
        ]


    def search_all(
        self,
        query: str,
        n_results: int = 5,
    ) -> List[Dict]:

        return self.store.search(
            query,
            n_results,
        )


    def get_stats(self) -> Dict[str, int]:

        counts = {}

        for doc in self.store.documents:

            t = doc["metadata"].get("type", "unknown")

            counts[t] = counts.get(t, 0) + 1

        counts["total_documents"] = self.store.get_count()

        return counts