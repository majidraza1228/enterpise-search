"""Smoke test: the FastAPI app starts and /health responds."""

from __future__ import annotations

import pytest
from httpx import ASGITransport, AsyncClient

from src.api.main import build_app


@pytest.fixture()
async def client() -> AsyncClient:  # type: ignore[override]
    app = build_app()
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


async def test_health_returns_ok(client: AsyncClient) -> None:
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}
