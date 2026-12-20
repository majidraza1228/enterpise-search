"""Shared API response models."""

from __future__ import annotations

from pydantic import BaseModel


class ErrorResponse(BaseModel):
    error: str
    detail: str


class MetaBlock(BaseModel):
    total: int
