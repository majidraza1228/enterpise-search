"""FastAPI application factory for the enterprise search service."""

from __future__ import annotations

from fastapi import FastAPI


def build_app() -> FastAPI:
    app = FastAPI(title="Enterprise Search", version="0.1.0")

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = build_app()
