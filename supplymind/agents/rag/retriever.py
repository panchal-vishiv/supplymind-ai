"""Page-aware PDF retrieval. Rebuild from text instead of loading pickled indexes."""

import re
from functools import cached_property
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from threading import RLock

import faiss
import numpy as np
from langchain_core.documents import Document
from pypdf import PdfReader
from rank_bm25 import BM25Okapi


def tokens(text):
    return re.findall(r"\w+", text.lower())


def fuse(*lists):
    scores = {}
    for ranking in lists:
        for rank, key in enumerate(ranking, 1):
            scores[key] = scores.get(key, 0) + 1 / (60 + rank)
    return sorted(scores, key=scores.get, reverse=True)


def chunks(data, name):
    for page_num, page in enumerate(PdfReader(BytesIO(data)).pages, 1):
        text = " ".join((page.extract_text() or "").split())
        for start in range(0, len(text), 800):
            yield Document(
                page_content=text[start : start + 950],
                metadata={"source": name, "page": page_num},
            )


class RAGRetriever:
    def __init__(self, root=Path("data/documents"), uploads=Path(".runtime/uploads")):
        self.root = root
        self.uploads = uploads
        self.lock = RLock()
        self.ready = False

    def files(self):
        return sorted(self.root.rglob("*.pdf")) + sorted(self.uploads.glob("*.pdf"))

    def catalog(self):
        return [
            {
                "name": p.name,
                "bytes": p.stat().st_size,
                "editable": p.parent == self.uploads,
            }
            for p in self.files()
        ]

    def change(self, name, data=None):
        if not re.fullmatch(r"[\w][\w .()-]{0,120}\.pdf", name):
            raise ValueError("Use a simple filename ending in .pdf")
        with self.lock:
            self.uploads.mkdir(parents=True, exist_ok=True)
            path = self.uploads / name
            if data is None:
                path.unlink(missing_ok=True)
            else:
                if name in {p.name for p in self.files()}:
                    raise ValueError("Duplicate filename")
                if not sum(1 for _ in chunks(data, name)):
                    raise ValueError("No readable text")
                path.write_bytes(data)
            self.ready = False

    @cached_property
    def encoder(self):
        from sentence_transformers import SentenceTransformer

        return SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2", device="cpu"
        )

    @cached_property
    def reranker(self):
        from sentence_transformers import CrossEncoder

        return CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2", device="cpu")

    def index(self):
        docs = []
        cache = Path(".runtime/vectors")
        cache.mkdir(parents=True, exist_ok=True)
        index = faiss.IndexFlatIP(384)
        for path in self.files():
            data = path.read_bytes()
            pages = list(chunks(data, path.name))
            if not pages:
                continue
            dest = cache / (sha256(b"minilm-v1" + data).hexdigest() + ".npy")
            if not dest.exists():
                values = self.encoder.encode(
                    [d.page_content for d in pages], normalize_embeddings=True
                )
                np.save(dest, values)
            index.add(np.load(dest, allow_pickle=False))
            docs.extend(pages)
        if not docs:
            raise ValueError("No indexed documents")
        self.docs, self.dense = docs, index
        self.bm25 = BM25Okapi([tokens(d.page_content) for d in docs])
        self.ready = True

    def retrieve(self, query, k=5, mode="rerank"):
        with self.lock:
            if not self.ready:
                self.index()
            vector = self.encoder.encode([query], normalize_embeddings=True)
            ids = self.dense.search(vector, min(len(self.docs), max(20, k)))[1][
                0
            ].tolist()
            if mode != "dense":
                scores = self.bm25.get_scores(tokens(query))
                sparse = [int(i) for i in np.argsort(-scores)[:20] if scores[i] > 0]
                ids = fuse(ids, sparse)
            docs = [self.docs[i] for i in ids[: max(20, k)]]
            if mode == "rerank":
                scores = self.reranker.predict([(query, d.page_content) for d in docs])
                docs = [docs[i] for i in np.argsort(-np.atleast_1d(scores))]
            return docs[:k]
