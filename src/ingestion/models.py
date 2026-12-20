"""Ingestion request/response models."""

from __future__ import annotations

from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field

SourceType = Literal["slack", "email", "jira", "confluence", "drive"]
SOURCE_TYPES: tuple[str, ...] = ("slack", "email", "jira", "confluence", "drive")


class IngestRequest(BaseModel):
    source_type: SourceType
    doc_id: str = Field(default_factory=lambda: str(uuid4()))
    title: str
    content: str
    metadata: dict[str, str] = Field(default_factory=dict)


class IngestResponse(BaseModel):
    doc_id: str
    chunk_count: int
    status: Literal["ingested"] = "ingested"


class Chunk(BaseModel):
    chunk_id: str
    doc_id: str
    source_type: str
    title: str
    content: str
    chunk_index: int
    metadata: dict[str, str] = Field(default_factory=dict)
