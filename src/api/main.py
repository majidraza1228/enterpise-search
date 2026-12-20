"""FastAPI application factory for the enterprise search service."""

from __future__ import annotations

from fastapi import FastAPI

from src.api.routes_ask import router as ask_router
from src.api.routes_evals import router as evals_router
from src.api.routes_ingest import router as ingest_router
from src.api.routes_search import router as search_router


def build_app() -> FastAPI:
    app = FastAPI(title="Enterprise Search", version="0.1.0")

    app.include_router(ingest_router)
    app.include_router(search_router)
    app.include_router(ask_router)
    app.include_router(evals_router)

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = build_app()
