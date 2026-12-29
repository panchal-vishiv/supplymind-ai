# SupplyMind AI

SupplyMind AI is a multi agent AI platform for supply chain intelligence. It combines structured database querying with Retrieval Augmented Generation to answer business questions, analyze operational data, and generate executive reports using natural language.

The platform uses LangGraph to orchestrate multiple AI agents and includes a human approval step before SQL execution for safer database interactions.

## Features

* Natural language to SQL generation
* Dynamic PostgreSQL schema understanding
* Human approval before SQL execution (enter `y` or `n` in the terminal running the server)
* Secure SQL validation and execution
* Retrieval Augmented Generation using FAISS
* AI powered business analytics
* Executive report generation with insights and recommendations
* Intelligent workflow routing using LangGraph
* Multi agent architecture with specialized AI agents

## Architecture

```
                           User
                             |
                             v
                     Supervisor Agent
                      /             \
                     /               \
                    v                 v
              SQL Workflow      RAG Workflow
                    |
                    v
             SQL Generation
                    |
                    v
            Human Approval
                    |
                    v
             SQL Execution
                    |
                    v
             Analytics Agent
                    |
                    v
              Report Agent
```

## Workflow

### SQL Workflow

User Question

↓

Supervisor Agent

↓

SQL Generation

↓

Human Approval

↓

SQL Execution

↓

Analytics

↓

Executive Report

### RAG Workflow

User Question

↓

Supervisor Agent

↓

RAG Agent

↓

Answer

## Agents

### Supervisor Agent

Determines whether a user query should be handled by the SQL workflow or the RAG workflow.

### SQL Agent

Generates PostgreSQL queries from natural language using the database schema and validates the generated SQL.

### Human Approval Node

Displays the generated SQL and requests user approval before executing it against the database.

### SQL Execution Node

Executes the approved SQL query and returns structured results from PostgreSQL.

### RAG Agent

Answers conceptual supply chain questions using enterprise documents indexed with FAISS.

### Analytics Agent

Processes SQL query results to generate KPIs, business insights, and analytical summaries.

### Report Agent

Produces executive summaries, recommendations, and business reports from analytics results.

## Tech Stack

Python

LangGraph

LangChain

OpenRouter

PostgreSQL

SQLAlchemy

FAISS

Hugging Face Embeddings

Transformers

## Example Queries

Show top 5 selling products

List delayed shipments

Average inventory by warehouse

Generate a sales report

Analyze inventory performance

Executive summary of delayed shipments

What is supply chain management?

Explain EOQ

## Project Structure

```text
src/
├── agents/
│   ├── sql/
│   ├── rag/
│   ├── analytics/
│   └── report/
├── graph/
├── llm/
├── supervisor/
├── database/
└── utils/

tests/

data/
```

## Getting Started

Clone the repository.

```bash
git clone https://github.com/<your-username>/supplymind-ai.git
cd supplymind-ai
```

Create a virtual environment.

```bash
conda create -n supplymind python=3.10
conda activate supplymind
```

Install dependencies.

```bash
pip install -r requirements.txt
```

Configure the environment variables.

```env
OPENROUTER_API_KEY=

OPENROUTER_MODEL=

OPENROUTER_BASE_URL=

DATABASE_URL=
```

Run the project.

```bash
python -m tests.test_orchestrator
```

## Sample Execution

User

```
Generate a sales report
```

Workflow

```
Supervisor Agent

↓

SQL Generation

↓

Human Approval

↓

SQL Execution

↓

Analytics Agent

↓

Report Agent
```

Output

```
Executive Summary

Key Findings

Business Insights

Recommendations
```

## License

This project is intended for learning and portfolio purposes.