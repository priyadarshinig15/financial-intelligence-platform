"""Run the research graph without requiring the API server."""

# ruff: noqa: E402

import asyncio
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.agents.graph import build_research_graph
from app.db.client import DatabaseClient
from app.llm.client import MockLLMClient
from app.rag.retriever import DocumentRetriever


async def main() -> None:
    graph = build_research_graph(
        llm=MockLLMClient(),
        db=DatabaseClient("demo://memory"),
        retriever=DocumentRetriever.demo(),
    )
    state = await graph.ainvoke(
        {
            "question": "What are the main growth risks for NVDA?",
            "tickers": ["NVDA"],
            "max_docs": 3,
            "trace": [],
            "documents": [],
            "citations": [],
            "generated_sql": None,
            "sql_rows": [],
            "answer": "",
            "eval_scores": {},
        }
    )
    print("answer:", state["answer"])
    print("generated_sql:", state["generated_sql"])
    print("eval_scores:", state["eval_scores"])


if __name__ == "__main__":
    asyncio.run(main())
