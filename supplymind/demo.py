"""Local examples for a credential-free preview. No external model calls."""

import re
from rank_bm25 import BM25Okapi
from .agents.rag.retriever import chunks, tokens

SUMMARY = """SELECT SUM(sale_price) AS revenue, COUNT(DISTINCT order_id) AS orders,
SUM(profit) AS profit, SUM(sale_price) / COUNT(DISTINCT order_id) AS average_order_value
FROM orders"""
MONTHLY = """SELECT SUBSTR(CAST(order_date AS TEXT), 1, 7) AS month,
SUM(sale_price) AS revenue, COUNT(DISTINCT order_id) AS orders,
SUM(profit) AS profit
FROM orders GROUP BY 1 ORDER BY 1"""


def choose(question):
    q = question.lower()
    if "sales report" in q or "sales performance" in q:
        return "analytics_report", MONTHLY
    if "region" in q and "sales" in q:
        return (
            "sql",
            "SELECT region, SUM(sale_price) AS revenue FROM orders GROUP BY region ORDER BY revenue DESC",
        )
    if "product" in q and ("revenue" in q or "sales" in q):
        match = re.search(r"top (\d{1,2})\b", q)
        limit = int(match[1]) if match else 5
        return (
            "sql",
            f"SELECT product, SUM(sale_price) AS revenue FROM orders GROUP BY product ORDER BY revenue DESC LIMIT {limit}",
        )
    if "total" in q or "how many orders" in q:
        return "sql", SUMMARY
    return "rag", ""


def search(library, q):
    with library.lock:
        docs = [d for p in library.files() for d in chunks(p.read_bytes(), p.name)]
    terms = [
        t
        for t in tokens(q)
        if len(t) > 2
        and t
        not in "what are the how with and for its explain example between difference".split()
    ]
    if docs:
        scores = BM25Okapi([tokens(d.page_content) for d in docs]).get_scores(terms)
        idx = scores.argmax()
        if scores[idx] > 0:
            doc = docs[idx]
            text = doc.page_content
            if doc.metadata["source"] == "Operations.pdf":
                text = text.split("NOTES", 1)[-1].strip()[2:].strip()
            if "EOQ" in text:
                text += r"\[Q^* = \sqrt{\frac{2DS}{H}}\]"
            return {
                "answer": "**Best matching passage**\n\n" + text + " [1]",
                "sources": [doc.metadata],
            }
    return {
        "answer": "No matching passage. Try “What is safety stock?” or “Show sales by region”.",
        "sources": [],
    }
