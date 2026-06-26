from dataclasses import dataclass
import re

from app.llm.client import LLMClient


SCHEMA_HINT = """
Tables:
- financial_metrics(ticker text, metric text, fiscal_period text, value numeric)
- market_prices(ticker text, price_date date, close numeric, volume bigint)
- research_events(ticker text, event_date date, event_type text, summary text)

Rules:
- Generate one PostgreSQL SELECT query only.
- Use :tickers as the ticker bind parameter when filtering tickers.
- Never mutate data.
"""


@dataclass(frozen=True)
class SqlGuardVerdict:
    is_safe: bool
    reason: str


def extract_sql(text: str) -> str:
    fenced = re.search(r"```(?:sql)?\s*(.*?)```", text, flags=re.IGNORECASE | re.DOTALL)
    if fenced:
        return fenced.group(1).strip()
    return text.strip().rstrip(";")


def guard_select_sql(sql: str) -> SqlGuardVerdict:
    normalized = sql.strip().rstrip(";")
    lowered = normalized.lower()
    blocked = {
        "insert",
        "update",
        "delete",
        "drop",
        "alter",
        "create",
        "truncate",
        "grant",
        "revoke",
        "copy",
        "execute",
    }

    if not lowered.startswith("select"):
        return SqlGuardVerdict(False, "Only SELECT statements are allowed.")
    if ";" in normalized:
        return SqlGuardVerdict(False, "Multiple SQL statements are not allowed.")
    if any(re.search(rf"\b{keyword}\b", lowered) for keyword in blocked):
        return SqlGuardVerdict(False, "SQL contains a blocked mutation or administrative keyword.")

    try:
        import sqlglot

        parser_sql = re.sub(r":\w+", "NULL", normalized)
        parsed = sqlglot.parse_one(parser_sql, read="postgres")
        if parsed.key.upper() != "SELECT":
            return SqlGuardVerdict(False, "Parsed SQL is not a SELECT statement.")
    except ImportError:
        pass
    except Exception as exc:
        return SqlGuardVerdict(False, f"SQL failed parser validation: {exc}")

    return SqlGuardVerdict(True, "SQL is read-only.")


async def generate_readonly_sql(llm: LLMClient, question: str, tickers: list[str]) -> str:
    prompt = f"""
{SCHEMA_HINT}

Question: {question}
Tickers: {tickers}

Return SQL only.
"""
    sql = extract_sql(
        await llm.complete(
            system="You are a careful financial Text-to-SQL agent.",
            prompt=prompt,
        )
    )
    verdict = guard_select_sql(sql)
    if not verdict.is_safe:
        raise ValueError(verdict.reason)
    return sql
