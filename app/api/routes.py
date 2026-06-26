from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse

from app.agents.graph import build_research_graph
from app.api.schemas import (
    EvalRequest,
    EvalResponse,
    ResearchRequest,
    ResearchResponse,
    SqlRequest,
    SqlResponse,
)
from app.db.client import DatabaseClient
from app.evals.metrics import evaluate_answer
from app.llm.client import build_llm_client
from app.rag.retriever import DocumentRetriever
from app.sql.text_to_sql import generate_readonly_sql, guard_select_sql

router = APIRouter()


@router.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    return RedirectResponse(url="/docs")


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/research", response_model=ResearchResponse)
async def research(payload: ResearchRequest, request: Request) -> ResearchResponse:
    settings = request.app.state.settings
    llm = build_llm_client(settings)
    db = DatabaseClient(settings.database_url)
    retriever = DocumentRetriever.demo()
    graph = build_research_graph(llm=llm, db=db, retriever=retriever)

    state = await graph.ainvoke(
        {
            "question": payload.question,
            "tickers": payload.tickers,
            "max_docs": payload.max_docs,
            "trace": [],
            "documents": [],
            "citations": [],
            "generated_sql": None,
            "sql_rows": [],
            "answer": "",
            "eval_scores": {},
        }
    )

    return ResearchResponse(
        question=state["question"],
        answer=state["answer"],
        citations=state["citations"],
        generated_sql=state["generated_sql"],
        sql_rows=state["sql_rows"],
        eval_scores=state["eval_scores"],
        trace=state["trace"],
    )


@router.post("/sql/generate", response_model=SqlResponse)
async def sql_generate(payload: SqlRequest, request: Request) -> SqlResponse:
    llm = build_llm_client(request.app.state.settings)
    sql = await generate_readonly_sql(llm, payload.question, payload.tickers)
    verdict = guard_select_sql(sql)
    return SqlResponse(sql=sql, is_safe=verdict.is_safe, reason=verdict.reason)


@router.post("/eval/run", response_model=EvalResponse)
async def eval_run(payload: EvalRequest) -> EvalResponse:
    scores = evaluate_answer(
        question=payload.question,
        answer=payload.answer,
        citations=payload.citations,
        generated_sql=payload.generated_sql,
    )
    return EvalResponse(scores=scores)
