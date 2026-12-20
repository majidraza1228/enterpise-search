"""VectorStore protocol."""

from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class VectorStore(Protocol):
    async def upsert(
        self,
        chunks: list[dict[str, object]],
        vectors: list[list[float]],
    ) -> None: ...

    async def hybrid_search(
        self,
        query_vector: list[float],
        query_text: str,
        top_k: int,
        domain: str | None = None,
    ) -> list[dict[str, object]]: ...
