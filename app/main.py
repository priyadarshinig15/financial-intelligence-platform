from fastapi import FastAPI

from app.api.routes import router
from app.core.config import Settings


def create_app() -> FastAPI:
    settings = Settings()
    app = FastAPI(
        title="Financial Intelligence Platform",
        version="0.1.0",
        description="Multi-agent market research API with RAG, Text-to-SQL, and LLM evals.",
    )
    app.state.settings = settings
    app.include_router(router)
    return app


app = create_app()
