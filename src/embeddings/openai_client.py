"""OpenAI text-embedding-3-large adapter."""

from __future__ import annotations

from openai import AsyncOpenAI


class OpenAIEmbedder:
    def __init__(self, api_key: str, dimensions: int = 3072) -> None:
        self._client = AsyncOpenAI(api_key=api_key)
        self._dimensions = dimensions

    async def embed(self, texts: list[str]) -> list[list[float]]:
        response = await self._client.embeddings.create(
            model="text-embedding-3-large",
            input=texts,
            dimensions=self._dimensions,
        )
        return [item.embedding for item in response.data]
