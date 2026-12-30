# SupplyMind AI

**Multi-Agent Supply Chain Intelligence Platform**

SupplyMind AI lets analysts ask questions about sales, search supply chain documents and generate executive reports in natural language. A LangGraph supervisor routes each request to the appropriate workflow behind a FastAPI dashboard.

![Sales dashboard with monthly revenue, order totals and top categories](docs/screenshots/dashboard.png)

<details>
<summary>View SQL approval and evaluation screenshots</summary>

**SQL approval** — Review the proposed query before running it.

![Copilot showing the SQL for the five highest-revenue products and approval controls](docs/screenshots/approval.png)

**Local demo evaluation** — The scores below cover preset routing and keyword search. Live model checks are listed as “Not run”.

![Evaluation dashboard with workflow latency and local benchmark scores](docs/screenshots/evaluation.png)

</details>

## Key features

- **Text-to-SQL** generates and validates read-only queries. The SQL agent can attempt one correction if a query fails.
- **Human approval** pauses execution until the analyst approves the SQL. Repaired queries require fresh approval.
- **Hybrid RAG** combines FAISS vector search and BM25 keyword search, then reranks passages with a cross-encoder and cites source pages.
- **Executive reporting** turns query results into findings, recommendations and risks.
- **Optional Opik tracing** records workflow steps, latency and model usage.

## System architecture

```mermaid
flowchart TD
    A[User question] --> B[LangGraph supervisor]
    B -->|Data or report| C[SQL agent]
    C --> D[SQL validation]
    D --> E[Human approval]
    E -->|Approved| F[Read-only query]
    E -->|Rejected| G[Stop]
    F -->|Data| H[Result table]
    F -->|Report| I[Analytics and executive report]
    B -->|Document question| J[FAISS + BM25]
    J --> K[Cross-encoder reranking]
    K --> L[Answer with page citations]
```

## How it works

| Ask the copilot | What happens |
| --- | --- |
| Show the top five products by revenue. | Review the SQL, approve it and export the results as CSV. |
| Generate a sales report. | Approve the monthly aggregation and save the report as a PDF. |
| Explain Economic Order Quantity. | Read the answer and check the cited pages in the knowledge base. |

## Retrieval evaluation

The [development benchmark](evaluations/pages.json) measures how well each method ranks relevant pages for labeled supply chain questions. Scores cover the first three unique pages.

| Retrieval strategy | Recall@3 | MRR@3 | nDCG@3 |
| --- | ---: | ---: | ---: |
| BM25 | 95.83% | 0.917 | 0.918 |
| FAISS | 100% | 0.972 | 0.979 |
| **FAISS + BM25** | **100%** | **1.000** | **0.998** |
| Hybrid + reranking | 97.22% | 0.972 | 0.968 |

Hybrid retrieval improved Recall@3 by **4.17 percentage points** over BM25. It ranked a relevant page first for every benchmark question. The live workflow adds reranking, which scored lower on this dataset.

## Tech stack

| Component | Technologies |
| --- | --- |
| Orchestration and API | Python, LangGraph, LangChain, FastAPI |
| Retrieval | FAISS, BM25, Sentence Transformers |
| Database | SQLAlchemy, SQLite, PostgreSQL |
| Evaluation and tracing | RAGAS, Opik |
| Deployment | Docker Compose |

## Quick start

```bash
git clone https://github.com/panchal-vishiv/supplymind-ai.git
cd supplymind-ai
docker compose up --build
```

Open [localhost:8000](http://localhost:8000) for the local demo with preset queries and keyword search. No API key is required.

For live AI, copy [.env.example](.env.example) to `.env`, configure the provider key, model and base URL, set `INSTALL_RAG=true` and `APP_MODULE=api.main`, then rebuild. Keep the app local and use only data you can share with the configured provider.

## Dataset

The bundled [DataCo Supply Chain Dataset](https://doi.org/10.17632/8gx2fvg2k6.5) extract contains **180,519 order items across 65,752 distinct orders**. The knowledge base supports searchable supply chain PDFs.
