"""Cohere Rerank 4.0 Pro adapter."""

from __future__ import annotations

import logging

import cohere

logger = logging.getLogger(__name__)


class CohereReranker:
    def __init__(self, api_key: str, model: str) -> None:
        self._client = cohere.AsyncClient(api_key=api_key)
        self._model = model

    async def rerank(
        self,
        query: str,
        docs: list[dict[str, object]],
        top_n: int,
    ) -> list[dict[str, object]]:
        return docs[:top_n]
