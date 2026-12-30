"""Rank unique pages of the fixed starter corpus without an LLM."""

import argparse
from datetime import datetime, timezone
import json
from math import log2
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory
from rank_bm25 import BM25Okapi
from supplymind.agents.rag.retriever import RAGRetriever, chunks, tokens


def score(pages, expected, k=3):
    gold = set(expected)
    ranked = list(dict.fromkeys(pages))[:k]
    hits = [i for i, p in enumerate(ranked, 1) if p in gold]
    ideal = sum(1 / log2(i + 1) for i in range(1, min(k, len(gold)) + 1))
    return {
        "recall": len(hits) / len(gold),
        "mrr": 1 / hits[0] if hits else 0,
        "ndcg": sum(1 / log2(i + 1) for i in hits) / ideal,
    }


def benchmark(bm25_only=False):
    cases = json.loads(Path(__file__).with_name("pages.json").read_text())
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        pdf = root / "Operations.pdf"
        pdf.write_bytes((Path("data/documents") / pdf.name).read_bytes())
        docs = list(chunks(pdf.read_bytes(), pdf.name))
        bm25 = BM25Okapi([tokens(d.page_content) for d in docs])
        library = RAGRetriever(root, root / "unused")
        for mode in ["bm25"] if bm25_only else ["bm25", "dense", "hybrid", "rerank"]:
            rows = []
            for q, gold in cases:
                if mode == "bm25":
                    scores = bm25.get_scores(tokens(q))
                    ranked = [docs[i] for i in scores.argsort()[::-1] if scores[i] > 0]
                else:
                    ranked = library.retrieve(q, k=len(docs), mode=mode)
                pages = list(dict.fromkeys(d.metadata["page"] for d in ranked))[:3]
                rows.append(
                    dict(question=q, expected=gold, pages=pages, **score(pages, gold))
                )
            scores = {
                key: mean(row[key] for row in rows) for key in ("recall", "mrr", "ndcg")
            }
            record = dict(
                mode="local-" + mode,
                n=len(rows),
                scores=scores,
                cases=rows,
                at=datetime.now(timezone.utc).isoformat(),
            )
            dest = Path(".runtime/scores") / ("local-" + mode + ".json")
            dest.parent.mkdir(parents=True, exist_ok=True)
            temp = dest.with_suffix(".tmp")
            temp.write_text(json.dumps(record))
            temp.replace(dest)
            print(mode, len(rows), scores, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bm25", action="store_true")
    benchmark(parser.parse_args().bm25)
