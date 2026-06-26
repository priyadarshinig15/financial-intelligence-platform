from typing import Any, TypedDict

from app.rag.retriever import RetrievedDocument


class ResearchState(TypedDict):
    question: str
    tickers: list[str]
    max_docs: int
    trace: list[str]
    documents: list[RetrievedDocument]
    citations: list[str]
    generated_sql: str | None
    sql_rows: list[dict[str, Any]]
    answer: str
    eval_scores: dict[str, float | bool]
