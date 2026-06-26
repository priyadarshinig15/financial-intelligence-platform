from app.agents.state import ResearchState
from app.db.client import DatabaseClient
from app.evals.metrics import evaluate_answer
from app.llm.client import LLMClient
from app.rag.retriever import DocumentRetriever
from app.sql.text_to_sql import generate_readonly_sql


def make_nodes(llm: LLMClient, db: DatabaseClient, retriever: DocumentRetriever):
    async def planner(state: ResearchState) -> ResearchState:
        plan = await llm.complete(
            system="You are a financial research planning agent.",
            prompt=f"Plan the research workflow for: {state['question']}",
        )
        state["trace"].append(f"planner: {plan}")
        return state

    async def retrieve(state: ResearchState) -> ResearchState:
        docs = retriever.search(state["question"], state["tickers"], state["max_docs"])
        state["documents"] = docs
        state["citations"] = [doc.source for doc in docs]
        state["trace"].append(f"retriever: selected {len(docs)} documents")
        return state

    async def text_to_sql(state: ResearchState) -> ResearchState:
        sql = await generate_readonly_sql(llm, state["question"], state["tickers"])
        rows = await db.run_readonly_query(sql, {"tickers": state["tickers"] or ["NVDA"]})
        state["generated_sql"] = sql
        state["sql_rows"] = rows
        state["trace"].append(f"text_to_sql: returned {len(rows)} rows")
        return state

    async def analyze(state: ResearchState) -> ResearchState:
        doc_context = "\n\n".join(f"{doc.title}: {doc.text}" for doc in state["documents"])
        prompt = f"""
Question: {state['question']}
Tickers: {state['tickers']}
Documents:
{doc_context}

SQL rows:
{state['sql_rows']}

Identify the key market research findings and risks.
"""
        analysis = await llm.complete(system="You are a financial market analyst.", prompt=prompt)
        state["trace"].append(f"analyst: {analysis}")
        return state

    async def synthesize(state: ResearchState) -> ResearchState:
        prompt = f"""
Synthesize a final answer.

Question: {state['question']}
Citations: {state['citations']}
SQL rows: {state['sql_rows']}
Agent trace: {state['trace']}
"""
        state["answer"] = await llm.complete(
            system="You write concise, evidence-aware financial research answers.",
            prompt=prompt,
        )
        state["trace"].append("synthesis: completed final answer")
        return state

    async def evaluate(state: ResearchState) -> ResearchState:
        state["eval_scores"] = evaluate_answer(
            question=state["question"],
            answer=state["answer"],
            citations=state["citations"],
            generated_sql=state["generated_sql"],
        )
        state["trace"].append("evaluator: scored answer")
        return state

    return {
        "planner": planner,
        "retrieve": retrieve,
        "text_to_sql": text_to_sql,
        "analyze": analyze,
        "synthesize": synthesize,
        "evaluate": evaluate,
    }
