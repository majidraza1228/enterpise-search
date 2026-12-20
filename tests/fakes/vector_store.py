"""FakeVectorStore — in-memory hybrid search with domain filtering."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class _StoredChunk:
    chunk_id: str
    doc_id: str
    source_type: str
    title: str
    content: str


class FakeVectorStore:
    def __init__(self) -> None:
        self._chunks: dict[str, _StoredChunk] = {}

    async def upsert(
        self,
        chunks: list[dict[str, object]],
        vectors: list[list[float]],
    ) -> None:
        for chunk in chunks:
            cid = str(chunk["chunk_id"])
            self._chunks[cid] = _StoredChunk(
                chunk_id=cid,
                doc_id=str(chunk["doc_id"]),
                source_type=str(chunk["source_type"]),
                title=str(chunk["title"]),
                content=str(chunk.get("content", "")),
            )

    async def hybrid_search(
        self,
        query_vector: list[float],
        query_text: str,
        top_k: int,
        domain: str | None = None,
    ) -> list[dict[str, object]]:
        results = list(self._chunks.values())
        if domain is not None:
            results = [c for c in results if c.source_type == domain]
        results = results[:top_k]
        return [
            {
                "chunk_id": c.chunk_id,
                "doc_id": c.doc_id,
                "source_type": c.source_type,
                "title": c.title,
                "excerpt": c.content[:200],
                "score": 0.9,
            }
            for c in results
        ]
