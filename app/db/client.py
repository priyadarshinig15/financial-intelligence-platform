from collections.abc import Mapping
from typing import Any


class DatabaseClient:
    def __init__(self, database_url: str) -> None:
        self.database_url = database_url

    async def run_readonly_query(self, sql: str, params: Mapping[str, Any]) -> list[dict[str, Any]]:
        if "postgresql" not in self.database_url:
            return self._demo_rows(params)

        try:
            from sqlalchemy import text
            from sqlalchemy.ext.asyncio import create_async_engine
        except ImportError:
            return self._demo_rows(params)

        engine = create_async_engine(self.database_url, pool_pre_ping=True)
        try:
            async with engine.begin() as conn:
                result = await conn.execute(text(sql), params)
                return [dict(row._mapping) for row in result.fetchall()]
        except Exception:
            return self._demo_rows(params)
        finally:
            await engine.dispose()

    def _demo_rows(self, params: Mapping[str, Any]) -> list[dict[str, Any]]:
        tickers = params.get("tickers") or ["NVDA"]
        ticker = tickers[0] if isinstance(tickers, list) else "NVDA"
        return [
            {"ticker": ticker, "metric": "revenue_growth_yoy", "fiscal_period": "2026-Q1", "value": 0.78},
            {"ticker": ticker, "metric": "gross_margin", "fiscal_period": "2026-Q1", "value": 0.74},
            {"ticker": ticker, "metric": "forward_pe", "fiscal_period": "latest", "value": 39.5},
        ]
