# SupplyMind AI

**A supply chain copilot for sales analysis, document search and executive reporting.**

SupplyMind routes questions through a LangGraph workflow. Analysts can inspect SQL before it runs, trace a policy answer to a PDF page, and export results from the same FastAPI dashboard.

| Try asking | What happens |
| --- | --- |
| Show the top 5 products by revenue. | Review the query, approve it and download the results as CSV. |
| What is safety stock? | Check the cited page of the included operations guide. |
| Generate a sales report. | Review the monthly aggregation and print the report as a PDF. |

The bundled [DataCo extract](https://doi.org/10.17632/8gx2fvg2k6.5) covers **180,519 order items across 65,752 distinct orders**. Counting distinct orders avoids inflating order volume when a purchase contains multiple products.

## Try the demo without an API key

With Docker Compose 2.24+ installed, run the following commands.

```sh
git clone https://github.com/panchal-vishiv/supplymind-ai.git
cd supplymind-ai
docker compose up --build
```

Open [SupplyMind](http://localhost:8000) or the [interactive API docs](http://localhost:8000/docs). The demo uses preset queries and keyword search. For live model routing and generation, follow the native setup below or see [Docker configuration](#docker-compose).

## Request flow

```mermaid
flowchart LR
  Browser --> API[FastAPI]
  API --> Router[LangGraph supervisor]
  Router --> Search[FAISS and BM25]
  Search --> Rank[Cross-encoder]
  Rank --> Answer[Answer with page citations]
  Router --> SQL[SQL validation]
  SQL --> Review[Approval checkpoint]
  Review -->|Approved| DB[Read-only query]
  DB --> Results[Rows or report]
  DB -->|One repair| SQL
```

A rejection ends the workflow. A repaired query returns to the approval step before it can run.

## Retrieval results

The local benchmark ranks pages for [36 labeled questions](evaluations/pages.json) on the eight-page [operations guide](data/documents/Operations.pdf). All scores use the top three unique pages.

| Method | Recall@3 | MRR@3 | nDCG@3 |
| --- | ---: | ---: | ---: |
| BM25 | 0.9583 | 0.9167 | 0.9182 |
| FAISS | 1.0000 | 0.9722 | 0.9795 |
| **FAISS + BM25** | **1.0000** | **1.0000** | **0.9978** |
| Hybrid + cross-encoder | 0.9722 | 0.9722 | 0.9678 |

Hybrid retrieval ranked a relevant page first for every question. The cross-encoder lowered ranking quality on this small corpus. The live pipeline includes reranking, so the strongest row describes the fusion stage alone. These scores measure page retrieval. Answer quality and SQL correctness have separate evaluations.

## Windows quick start

Install 64-bit Python 3.12. From the repository root in Command Prompt, run setup, edit your provider settings, then start the server.

```cmd
setup.cmd
notepad .env
start.cmd
```

Setup installs the AI dependencies, including PyTorch, which can take several minutes. It preserves an existing .env. Add your OpenRouter key for Copilot or leave it blank for the dashboard. No virtual environment activation is required. Run start.cmd again after configuration changes.

## Data and source control

SupplyMind includes a nine-column extract of the original repository's [DataCo dataset](https://doi.org/10.17632/8gx2fvg2k6.5) and an eight-page starter guide. The original customer details and third-party PDF collection are omitted. Keep .env, .venv and .runtime out of Git.

## Manual setup on Linux or macOS

Use Python 3.12 from the repository root.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev,rag]'
cp .env.example .env
python -m uvicorn supplymind.api.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 or /docs for the API. For a smaller dashboard-only install use `pip install -e '.[dev]'`. The first launch imports selected order-line fields from the bundled DataCo CSV to .runtime/orders.db. Sales use Order Item Total after discount. Order counts use distinct Order Id. The chart shows the latest available months in the dataset, including partial months.

Set OPENROUTER_API_KEY and OPENROUTER_MODEL in .env and restart for AI features. The first document query downloads both Hugging Face models and builds embeddings on CPU. Run `python -m supplymind.agents.rag.ingest` before starting the server to warm the cache. Uploaded PDFs must contain readable text, have a simple name ending in .pdf and be at most 10 MB. Only uploaded documents can be deleted.

For PostgreSQL set DATABASE_URL to an existing database with an orders table matching the fields defined in supplymind/agents/sql/executor.py. Use a dedicated read-only role limited to approved business tables with a restricted search path. The API does not migrate PostgreSQL.

## Credential-free preview

Run `python -m uvicorn supplymind.preview:app --port 3000` from the project root for the demo. Use the Copilot example buttons. This mode uses preset SQL, calculated sales summaries and BM25 passage search. It never measures LLM quality. Use start.cmd for live AI. For an OpenAI-compatible provider such as Groq, set OPENROUTER_BASE_URL, OPENROUTER_MODEL and OPENROUTER_API_KEY together. No key is bundled.

## Example workflow

1. Send `{"question":"Generate a sales report by category"}` to POST /query.
2. Inspect the returned SQL. POST /approval accepts the returned run_id and approval_id plus a boolean approve. A rejection ends the run. Any repaired query needs a new approval.
3. Direct questions return up to 100 rows. Report questions pass those rows to analytics and return a validated executive summary, findings, insights, recommendations and risks. Prefer aggregate queries. A row cap can hide part of a large result.
4. Try “What is safety stock?” for a document answer. Source numbers refer to the retrieved pages. Check those pages before relying on a claim.

## Design

- frontend/ contains native JavaScript, HTML and CSS. No separate build or Node server.
- supplymind/api/ owns HTTP contracts and app lifespan. supplymind/graph/ owns LangGraph routing and interrupts. supplymind/supervisor/ validates pending approval IDs against SQLite checkpoints.
- supplymind/agents/sql/ checks a single SELECT against an AST allowlist and enforces a five-second database budget. Generation or execution errors allow one repair.
- supplymind/agents/rag/ combines normalized MiniLM embeddings in FAISS with BM25 via reciprocal rank fusion. A MiniLM cross-encoder reranks up to 20 candidates for five page-aware passages.
- For optional tracing install `pip install -e '.[trace]'` and configure OPIK_API_KEY and OPIK_WORKSPACE. Inspect graph spans and provider-reported token usage in the supplymind project. Timing across approval pauses includes human review if measured from the client.

## Verification and benchmarks

```sh
python -m pytest -q
python -m evaluations.run references
# Live benchmarks below consume model credits
python -m evaluations.run sql
python -m pip install -e '.[rag,eval]'
python -m evaluations.run rag
```

Pytest runs the configured offline suite with mocked model responses.

The reference command executes eight reviewed queries without an LLM. The SQL benchmark automatically runs validated candidate queries only against a separate local DataCo copy. It measures initial correctness, final correctness and execution success. Comparison ignores column names, respects row and column order and allows half a cent of absolute numeric error. It excludes agent routing and user review.

The RAG benchmark compares dense, fused and reranked retrieval on four shared questions. It reports RAGAS context precision, recall and faithfulness. JUDGE_MODEL selects the evaluator. Latency percentiles cover retrieval and generation, excluding indexing and judging. Keep the corpus and models fixed and warm both models before comparing timing. Expand and independently review the starter cases before claiming general accuracy. These small sets are development checks.

## Operating limits

Run a single worker on a trusted local machine. This demo has no accounts or tenant isolation. Approval IDs are bearer secrets. Each question starts a separate run. Chat history is saved in this browser until deleted. Checkpoints persist across server restarts and can contain SQL and results. Deleting a PDF does not erase historical checkpoints or cached embeddings. Protect .runtime and clear it offline when appropriate. Questions, schema, selected results and excerpts may be sent to the configured model provider. Enabling tracing sends additional workflow data to Opik. Use only authorized, non-sensitive data. Do not expose this service publicly without authentication, authorization, resource controls and a data retention policy.

## Evaluation dashboard

Run commands from the project root with the server's virtual environment active. Refresh Evaluation after each command. Results persist locally in .runtime/scores, one latest JSON file per benchmark. Each includes per-case results and timing. Never commit these files.

- `python -m evaluations.run demo` checks ten preset routes and four expected starter guide pages with keyword retrieval. These are regression checks, not model performance.
- `python -m evaluations.run routing` measures live routing on the same ten prompts.
- `python -m evaluations.run sql` and `python -m evaluations.run rag` populate the SQL and RAGAS tables. These and live routing use external model calls. Set JUDGE_MODEL to a compatible evaluator on your configured provider before running RAGAS.
- The latest 200 graph invocations are held in process memory. Each request and approval is a separate step. Percentiles include errors. A dash denotes missing data. No prompts or results are stored in this activity view. Use the same model, dataset and judge for comparisons.

## Conversations, streaming and downloads

Copilot stores turns and pending approvals in browser local storage. Use a private browser profile with non-sensitive data. Deleting a chat clears the local copy only. Up to three recent completed turns (questions and short answer, report or SQL excerpts) go to the live model to resolve follow-ups. New chat starts without prior context. In demo mode try “Top 5 products by revenue” followed by “Now top 2”.

POST /query/stream emits newline-delimited JSON workflow events and live retrieval answer chunks. The final result includes citations or an approval request. SQL and report results remain structured. Download CSV exports returned rows only. Use Print / Save PDF on a report and select the browser's PDF destination.

## Local ranking experiment

Run `python -m evaluations.retrieval --bm25` for keyword ranking or `python -m evaluations.retrieval` for all four methods with the rag dependencies. Initial model downloads require internet. These commands never use Groq or overwrite RAGAS scores. They evaluate 36 manually labeled prompts on Operations.pdf alone. Recall@3 measures the fraction of labeled pages in the first three unique pages. MRR@3 uses the first relevant rank. nDCG@3 discounts hits at lower ranks. These are small development checks, not generalization estimates. Inspect per-question rankings in .runtime/scores/local-*.json and refresh Evaluation.

## Docker Compose

Run `docker compose up --build` with Compose 2.24+ for the local demo at http://localhost:8000. Stop the native server first or set HOST_PORT to a free port. The named state volume is separate from your native .runtime. To use live AI, add INSTALL_RAG=true and APP_MODULE=api.main to .env along with your provider settings and rebuild. Optional evaluation and Opik dependencies are installed separately on the host. Do not expose the single-user app to the public internet.
