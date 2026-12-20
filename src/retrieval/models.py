"""Retrieval request/response models."""

from __future__ import annotations

from pydantic import BaseModel, Field


class RetrievedChunk(BaseModel):
    chunk_id: str
    doc_id: str
    source_type: str
    title: str
    excerpt: str
    score: float


class SearchRequest(BaseModel):
    query: str
    top_k: int = Field(default=10, ge=1, le=50)
    domain: str | None = None


class SearchResponse(BaseModel):
    data: list[RetrievedChunk]
    meta: dict[str, int]
