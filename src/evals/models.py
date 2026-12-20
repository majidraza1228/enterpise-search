"""Eval metrics models."""

from __future__ import annotations

from pydantic import BaseModel


class EvalMetrics(BaseModel):
    factuality: float
    context_recall: float
    context_precision: float
    p95_latency_ms: float
    p99_latency_ms: float


class EvalMetricsResponse(BaseModel):
    dataset: str
    metrics: EvalMetrics
    sample_count: int
