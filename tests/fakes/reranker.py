"""FakeCohereReranker — preserves order, truncates to top_n."""

from __future__ import annotations


class FakeCohereReranker:
    async def rerank(
        self,
        query: str,
        docs: list[dict[str, object]],
        top_n: int,
    ) -> list[dict[str, object]]:
        return docs[:top_n]
