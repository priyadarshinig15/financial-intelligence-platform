from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    question: str = Field(min_length=5)
    tickers: list[str] = Field(default_factory=list)
    max_docs: int = Field(default=5, ge=1, le=10)


class ResearchResponse(BaseModel):
    question: str
    answer: str
    citations: list[str]
    generated_sql: str | None
    sql_rows: list[dict]
    eval_scores: dict[str, float | bool]
    trace: list[str]


class SqlRequest(BaseModel):
    question: str = Field(min_length=5)
    tickers: list[str] = Field(default_factory=list)


class SqlResponse(BaseModel):
    sql: str
    is_safe: bool
    reason: str


class EvalRequest(BaseModel):
    question: str
    answer: str
    citations: list[str] = Field(default_factory=list)
    generated_sql: str | None = None


class EvalResponse(BaseModel):
    scores: dict[str, float | bool]
