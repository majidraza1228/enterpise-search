"""Application settings read from environment variables."""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-6"
    cohere_api_key: str = ""
    cohere_rerank_model: str = "rerank-english-v3.0"
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str = ""
    qdrant_collection: str = "enterprise-search"
    embedding_dimensions: int = 3072
    eval_dataset_path: str = ""
    arize_space_id: str = ""
    arize_api_key: str = ""

    model_config = SettingsConfigDict(extra="ignore")
