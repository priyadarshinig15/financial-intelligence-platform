# Multi-Agent Financial Intelligence Platform

A production-oriented starter platform for automated market research and financial intelligence. The system combines agent orchestration, retrieval augmented generation, guarded Text-to-SQL, PostgreSQL-backed financial data, and lightweight LLM evaluation pipelines behind a FastAPI service.

The project is intentionally runnable without paid APIs: it uses a deterministic mock LLM by default, while keeping clean adapters for OpenAI, PostgreSQL, LangGraph, and pgvector-based retrieval.

## What It Does

- Orchestrates a multi-agent research workflow with LangGraph-compatible graph execution.
- Retrieves market context from a research corpus using a RAG-ready retriever interface.
- Generates safe, read-only PostgreSQL queries from natural-language finance questions.
- Runs SQL against a PostgreSQL-ready financial schema, with a demo fallback for local development.
- Synthesizes a final research answer with citations, SQL output, and agent traceability.
- Scores responses with evaluation metrics for completeness, grounding, citation use, and SQL safety.
- Exposes everything through FastAPI with Swagger docs at `/docs`.

## Architecture

```mermaid
flowchart LR
    Client["Client / Analyst"] --> API["FastAPI"]
    API --> Graph["Research Graph"]
    Graph --> Planner["Planner Agent"]
    Graph --> Retriever["RAG Retrieval Agent"]
    Graph --> SQLAgent["Text-to-SQL Agent"]
    Graph --> Analyst["Market Analysis Agent"]
    Graph --> Writer["Synthesis Agent"]
    Graph --> Evaluator["Evaluation Agent"]
    Retriever --> Corpus["Research Corpus / pgvector-ready documents"]
    SQLAgent --> Postgres["PostgreSQL financial tables"]
    Evaluator --> Scores["LLM evaluation scores"]
```

## Tech Stack

- **API:** FastAPI, Pydantic
- **Agent orchestration:** LangGraph with a manual fallback runner
- **LLM adapter:** OpenAI-compatible client plus local mock client
- **RAG:** Lightweight lexical retriever with pgvector-ready schema
- **Database:** PostgreSQL, SQLAlchemy async, asyncpg
- **SQL safety:** sqlglot parser validation and mutation guardrails
- **Evaluation:** deterministic response and SQL quality metrics
- **Quality:** pytest, ruff

## Project Structure

```text
app/
  agents/       Research graph, state, and agent nodes
  api/          FastAPI routes and request/response schemas
  core/         Settings and configuration
  db/           Database adapter and demo fallback rows
  evals/        Evaluation metrics
  llm/          Mock and OpenAI LLM clients
  rag/          Document retrieval service
  sql/          Text-to-SQL generation and guardrails
scripts/
  schema.sql    PostgreSQL schema and sample data
  smoke_test.py End-to-end local workflow smoke test
tests/          API, graph, and SQL safety tests
```

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
copy .env.example .env
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open:

- API docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- Health check: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

The root URL redirects to `/docs`.

## Optional PostgreSQL Setup

The app can run without PostgreSQL because the database client includes a demo fallback. To use the provided PostgreSQL schema and seed data:

```powershell
docker compose up -d postgres
```

The database service uses the `pgvector/pgvector:pg16` image and loads `scripts/schema.sql` on first startup.

## Environment Variables

Create `.env` from `.env.example`:

```env
APP_ENV=local
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini
DATABASE_URL=postgresql+asyncpg://finance:finance@localhost:5432/finance
USE_MOCK_LLM=true
LOG_LEVEL=INFO
```

Set `USE_MOCK_LLM=false` and provide `OPENAI_API_KEY` when you want live model calls.

## API Usage

### Run Full Research Workflow

```powershell
Invoke-RestMethod `
  -Method Post `
  -Uri http://127.0.0.1:8000/research `
  -ContentType "application/json" `
  -Body '{
    "question": "What are the main growth risks for NVDA?",
    "tickers": ["NVDA"],
    "max_docs": 4
  }'
```

Response includes:

- final research answer
- citations from retrieved documents
- generated SQL
- SQL result rows
- evaluation scores
- agent trace

### Generate Guarded SQL

```powershell
Invoke-RestMethod `
  -Method Post `
  -Uri http://127.0.0.1:8000/sql/generate `
  -ContentType "application/json" `
  -Body '{"question":"Show recent metrics for NVDA","tickers":["NVDA"]}'
```

### Run Evaluation

```powershell
Invoke-RestMethod `
  -Method Post `
  -Uri http://127.0.0.1:8000/eval/run `
  -ContentType "application/json" `
  -Body '{
    "question": "What are the risks?",
    "answer": "The key risks include valuation, supply constraints, and regulation.",
    "citations": ["demo://research/semis-risk"],
    "generated_sql": "SELECT ticker, metric FROM financial_metrics LIMIT 5"
  }'
```

## Development

Run tests:

```powershell
pytest
```

Run lint:

```powershell
ruff check .
```

Run the end-to-end smoke test without starting the API:

```powershell
python scripts\smoke_test.py
```

## Design Notes

- SQL generation is constrained to one read-only `SELECT` statement.
- The SQL guard blocks mutation and administrative keywords before execution.
- The mock LLM keeps demos and tests deterministic.
- The graph has a manual fallback so the core workflow still runs if LangGraph is unavailable.
- Retrieval is intentionally modular so pgvector or an external vector store can replace the demo retriever.

## Roadmap

- Add ingestion jobs for SEC filings, earnings transcripts, broker notes, and market news.
- Replace the demo retriever with embeddings and pgvector similarity search.
- Persist agent traces, generated SQL, citations, and evaluation scores.
- Add user authentication and workspace-level research history.
- Add a dashboard for query history, audit logs, and score trends.
- Expand evaluation with regression datasets and model-graded rubrics.

## Disclaimer

This project is for research and engineering demonstration purposes only. It does not provide financial advice, investment recommendations, or trading signals.
