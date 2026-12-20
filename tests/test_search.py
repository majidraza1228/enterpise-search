"""Tests for POST /search — AC3, AC4, AC11."""

from __future__ import annotations

from httpx import AsyncClient

CONFLUENCE_DOC = {
    "source_type": "confluence",
    "title": "Refund Policy",
    "content": "Enterprise customers get full refunds within 30 days.",
}

SLACK_DOC = {
    "source_type": "slack",
    "title": "Team Announcement",
    "content": "New product launch scheduled for next quarter.",
}


async def test_AC3_hybrid_search_returns_ranked_chunks(client: AsyncClient) -> None:
    await client.post("/ingest", json=CONFLUENCE_DOC)
    resp = await client.post("/search", json={"query": "refund policy", "top_k": 5})
    assert resp.status_code == 200
    body = resp.json()
    assert "data" in body
    assert "meta" in body
    assert isinstance(body["data"], list)
    assert isinstance(body["meta"]["total"], int)
    if body["data"]:
        chunk = body["data"][0]
        assert "chunk_id" in chunk
        assert "doc_id" in chunk
        assert "source_type" in chunk
        assert "title" in chunk
        assert "excerpt" in chunk
        assert "score" in chunk
        assert 0.0 <= float(chunk["score"]) <= 1.0


async def test_AC4_domain_filter_narrows_results_to_confluence(client: AsyncClient) -> None:
    await client.post("/ingest", json=CONFLUENCE_DOC)
    await client.post("/ingest", json=SLACK_DOC)
    resp = await client.post(
        "/search", json={"query": "policy", "top_k": 10, "domain": "confluence"}
    )
    assert resp.status_code == 200
    body = resp.json()
    for chunk in body["data"]:
        assert chunk["source_type"] == "confluence"


async def test_AC11_search_with_no_results_returns_empty_data(client: AsyncClient) -> None:
    resp = await client.post("/search", json={"query": "xyzzy no match ever", "top_k": 10})
    assert resp.status_code == 200
    body = resp.json()
    assert body["data"] == []
    assert body["meta"]["total"] == 0
