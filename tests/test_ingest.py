"""Tests for POST /ingest — AC1, AC2."""

from __future__ import annotations

from httpx import AsyncClient

VALID_INGEST_PAYLOAD = {
    "source_type": "confluence",
    "title": "Enterprise Refund Policy",
    "content": "Enterprise customers are eligible for a full refund within 30 days of purchase. "
    "This applies to all enterprise tier subscriptions and licenses. "
    "Contact support@example.com to initiate a refund request.",
}


async def test_AC1_ingest_returns_doc_id_and_chunk_count(client: AsyncClient) -> None:
    resp = await client.post("/ingest", json=VALID_INGEST_PAYLOAD)
    assert resp.status_code == 200
    body = resp.json()
    assert isinstance(body["doc_id"], str)
    assert len(body["doc_id"]) > 0
    assert isinstance(body["chunk_count"], int)
    assert body["chunk_count"] >= 1
    assert body["status"] == "ingested"


async def test_AC2_ingest_rejects_missing_content_field(client: AsyncClient) -> None:
    payload = {"source_type": "confluence", "title": "Policy"}
    resp = await client.post("/ingest", json=payload)
    assert resp.status_code == 422
    body = resp.json()
    assert "detail" in body
    locs = [err["loc"] for err in body["detail"]]
    assert any("content" in loc for loc in locs)
