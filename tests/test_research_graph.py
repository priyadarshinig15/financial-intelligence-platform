from app.agents.graph import build_research_graph
from app.db.client import DatabaseClient
from app.llm.client import MockLLMClient
from app.rag.retriever import DocumentRetriever


async def test_research_graph_returns_answer() -> None:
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
    assert state["answer"]
    assert state["generated_sql"]
    assert state["eval_scores"]["sql_safe"] is True
