"""FastAPI dependency providers. Tests override these via app.dependency_overrides."""

from __future__ import annotations

from typing import Any

from src.api.settings import Settings
from src.embeddings.openai_client import OpenAIEmbedder
from src.generation.anthropic_client import AnthropicLLMClient
from src.reranking.cohere_client import CohereReranker
from src.retrieval.qdrant_client import QdrantVectorStore


def get_settings() -> Settings:
    return Settings()


def get_embedder() -> Any:
    settings = get_settings()
    return OpenAIEmbedder(api_key=settings.openai_api_key, dimensions=settings.embedding_dimensions)


def get_vector_store() -> Any:
    settings = get_settings()
    return QdrantVectorStore(
        url=settings.qdrant_url,
        api_key=settings.qdrant_api_key,
        collection=settings.qdrant_collection,
        dimensions=settings.embedding_dimensions,
    )


def get_reranker() -> Any:
    settings = get_settings()
    return CohereReranker(api_key=settings.cohere_api_key, model=settings.cohere_rerank_model)


def get_llm_client() -> Any:
    settings = get_settings()
    return AnthropicLLMClient(api_key=settings.anthropic_api_key, model=settings.anthropic_model)
