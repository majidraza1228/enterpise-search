"""Reranking models."""

from __future__ import annotations

from pydantic import BaseModel


class RerankedChunk(BaseModel):
    chunk_id: str
    doc_id: str
    source_type: str
    title: str
    excerpt: str
    score: float
