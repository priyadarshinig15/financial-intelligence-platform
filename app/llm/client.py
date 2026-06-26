from typing import Protocol
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.core.config import Settings


class LLMClient(Protocol):
    async def complete(self, system: str, prompt: str) -> str:
        """Return a model completion for a system prompt and user prompt."""


class MockLLMClient:
    async def complete(self, system: str, prompt: str) -> str:
        lowered = prompt.lower()
        if "synthesize" in lowered or "final answer" in lowered:
            return (
                "The company shows strong AI-led demand and revenue momentum, but the main "
                "research risks are valuation sensitivity, supply constraints, margin pressure, "
                "customer concentration, and regulation-driven uncertainty. The SQL snapshot and "
                "retrieved sources should be reviewed together before making an investment decision."
            )

        if "plan" in lowered:
            return "Review recent growth drivers, quantify financial trend data, identify risks, then synthesize."

        if "return sql only" in lowered or "text-to-sql" in system.lower():
            return (
                "SELECT ticker, metric, fiscal_period, value "
                "FROM financial_metrics "
                "WHERE ticker = ANY(:tickers) "
                "ORDER BY fiscal_period DESC "
                "LIMIT 20"
            )

        return (
            "Key market research themes include growth trajectory, margin durability, demand signals, "
            "capital intensity, competitive position, and macro or regulatory risk."
        )


class OpenAILLMClient:
    def __init__(self, api_key: str, model: str) -> None:
        self.model = model
        from openai import AsyncOpenAI

        self.client = AsyncOpenAI(api_key=api_key)

    async def complete(self, system: str, prompt: str) -> str:
        response = await self.client.responses.create(
            model=self.model,
            instructions=system,
            input=prompt,
        )
        return response.output_text


def build_llm_client(settings: "Settings") -> LLMClient:
    if settings.use_mock_llm or not settings.openai_api_key:
        return MockLLMClient()
    return OpenAILLMClient(api_key=settings.openai_api_key, model=settings.openai_model)
