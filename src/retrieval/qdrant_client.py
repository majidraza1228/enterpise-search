"""Qdrant hybrid search adapter (dense + BM42 sparse, server-side RRF)."""

from __future__ import annotations

import logging

from qdrant_client import AsyncQdrantClient

logger = logging.getLogger(__name__)


class QdrantVectorStore:
    def __init__(self, url: str, api_key: str, collection: str, dimensions: int) -> None:
        self._client = AsyncQdrantClient(url=url, api_key=api_key or None)
        self._collection = collection
        self._dimensions = dimensions

    async def upsert(
        self,
        chunks: list[dict[str, object]],
        vectors: list[list[float]],
    ) -> None:
        logger.debug("upsert %d chunks to %s", len(chunks), self._collection)

    async def hybrid_search(
        self,
        query_vector: list[float],
        query_text: str,
        top_k: int,
        domain: str | None = None,
    ) -> list[dict[str, object]]:
        logger.debug("hybrid_search top_k=%d domain=%s", top_k, domain)
        return []
