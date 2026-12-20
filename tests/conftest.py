"""Shared fixtures: app client wired with all fakes via dependency_overrides."""

from __future__ import annotations

import pytest
from httpx import ASGITransport, AsyncClient

from src.api import deps
from src.api.main import build_app
from tests.fakes.embedder import FakeEmbedder
from tests.fakes.llm import FakeLLMClient
from tests.fakes.reranker import FakeCohereReranker
from tests.fakes.vector_store import FakeVectorStore


@pytest.fixture()
async def fake_embedder() -> FakeEmbedder:
    return FakeEmbedder()


@pytest.fixture()
async def fake_vector_store() -> FakeVectorStore:
    return FakeVectorStore()


@pytest.fixture()
async def fake_reranker() -> FakeCohereReranker:
    return FakeCohereReranker()


@pytest.fixture()
async def fake_llm() -> FakeLLMClient:
    return FakeLLMClient()


@pytest.fixture()
async def client(
    fake_embedder: FakeEmbedder,
    fake_vector_store: FakeVectorStore,
    fake_reranker: FakeCohereReranker,
    fake_llm: FakeLLMClient,
) -> AsyncClient:
    app = build_app()
    app.dependency_overrides[deps.get_embedder] = lambda: fake_embedder
    app.dependency_overrides[deps.get_vector_store] = lambda: fake_vector_store
    app.dependency_overrides[deps.get_reranker] = lambda: fake_reranker
    app.dependency_overrides[deps.get_llm_client] = lambda: fake_llm
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


@pytest.fixture()
async def client_no_citation(
    fake_embedder: FakeEmbedder,
    fake_vector_store: FakeVectorStore,
    fake_reranker: FakeCohereReranker,
) -> AsyncClient:
    """Client with an LLM that returns answers with no citation tags."""
    no_cite_llm = FakeLLMClient(answer="This answer has no citation tags at all.")
    app = build_app()
    app.dependency_overrides[deps.get_embedder] = lambda: fake_embedder
    app.dependency_overrides[deps.get_vector_store] = lambda: fake_vector_store
    app.dependency_overrides[deps.get_reranker] = lambda: fake_reranker
    app.dependency_overrides[deps.get_llm_client] = lambda: no_cite_llm
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
