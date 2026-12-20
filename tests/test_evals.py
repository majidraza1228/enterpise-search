"""Tests for GET /evals/{dataset}/metrics — AC9."""

from __future__ import annotations

import pathlib

import pytest
from httpx import AsyncClient

FIXTURE_PATH = pathlib.Path(__file__).parent / "fixtures" / "eval-mini.jsonl"


async def test_AC9_eval_metrics_endpoint_returns_all_required_fields(
    client: AsyncClient,
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("EVAL_DATASET_PATH", str(FIXTURE_PATH.parent))
    resp = await client.get("/evals/eval-mini/metrics")
    assert resp.status_code == 200
    body = resp.json()
    assert body["dataset"] == "eval-mini"
    assert isinstance(body["sample_count"], int)
    metrics = body["metrics"]
    assert isinstance(metrics["factuality"], float)
    assert isinstance(metrics["context_recall"], float)
    assert isinstance(metrics["context_precision"], float)
    assert isinstance(metrics["p95_latency_ms"], (int, float))
    assert isinstance(metrics["p99_latency_ms"], (int, float))


async def test_AC9_eval_unknown_dataset_returns_404(client: AsyncClient) -> None:
    resp = await client.get("/evals/nonexistent-dataset/metrics")
    assert resp.status_code == 404
    body = resp.json()
    assert body["error"] == "DATASET_NOT_FOUND"
