"""Tests for POST /ask — AC5, AC6, AC7, AC8."""

from __future__ import annotations

from httpx import AsyncClient

SEED_DOC = {
    "source_type": "confluence",
    "title": "Refund Policy",
    "content": "Enterprise customers are eligible for a full refund within 30 days of purchase. "
    "Contact support to initiate a request.",
}


async def test_AC5_ask_returns_answer_with_citations(client: AsyncClient) -> None:
    await client.post("/ingest", json=SEED_DOC)
    resp = await client.post("/ask", json={"question": "What is the refund policy?"})
    assert resp.status_code == 200
    body = resp.json()
    assert isinstance(body["answer"], str)
    assert len(body["answer"]) > 0
    assert isinstance(body["citations"], list)
    assert len(body["citations"]) >= 1
    assert body["citation_incomplete"] is False
    assert isinstance(body["latency_ms"], int)
    assert body["latency_ms"] > 0


async def test_AC6_citation_objects_fully_populated(client: AsyncClient) -> None:
    await client.post("/ingest", json=SEED_DOC)
    resp = await client.post("/ask", json={"question": "What is the refund policy?"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["citation_incomplete"] is False
    for citation in body["citations"]:
        assert isinstance(citation["ref"], int)
        assert isinstance(citation["chunk_id"], str)
        assert isinstance(citation["doc_id"], str)
        assert isinstance(citation["source_type"], str)
        assert isinstance(citation["title"], str)
        assert isinstance(citation["excerpt"], str)
        assert isinstance(citation["score"], float)


async def test_AC7_citation_enforcement_blocks_uncited_answers(
    client_no_citation: AsyncClient,
) -> None:
    await client_no_citation.post("/ingest", json=SEED_DOC)
    resp = await client_no_citation.post("/ask", json={"question": "Tell me something."})
    assert resp.status_code == 200
    body = resp.json()
    assert body["citation_incomplete"] is True
    assert body["answer"] is None
    assert body["citations"] == []


async def test_AC8_ask_rejects_unknown_domain_with_400(client: AsyncClient) -> None:
    resp = await client.post(
        "/ask",
        json={"question": "What is X?", "domain": "unknown-source"},
    )
    assert resp.status_code == 400
    body = resp.json()
    assert body["error"] == "INVALID_DOMAIN"
    assert "detail" in body
