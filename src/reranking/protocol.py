"""Reranker protocol."""

from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class Reranker(Protocol):
    async def rerank(
        self,
        query: str,
        docs: list[dict[str, object]],
        top_n: int,
    ) -> list[dict[str, object]]: ...
