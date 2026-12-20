"""Generation request/response models."""

from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


class Citation(BaseModel):
    ref: int
    chunk_id: str
    doc_id: str
    source_type: str
    title: str
    excerpt: str
    score: float


class CitationCheck(BaseModel):
    ok: bool
    cited_refs: set[int]


class AskRequest(BaseModel):
    question: str
    top_k: int = Field(default=10, ge=1, le=50)
    rerank_top_n: int = Field(default=3, ge=1, le=50)
    domain: str | None = None

    @model_validator(mode="after")
    def check_rerank_le_top_k(self) -> AskRequest:
        if self.rerank_top_n > self.top_k:
            raise ValueError("rerank_top_n must be <= top_k")
        return self


class AskResponse(BaseModel):
    answer: str | None
    citations: list[Citation]
    citation_incomplete: bool
    latency_ms: int
