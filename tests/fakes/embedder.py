"""FakeEmbedder — deterministic vectors keyed on text hash."""

from __future__ import annotations

import hashlib


class FakeEmbedder:
    async def embed(self, texts: list[str]) -> list[list[float]]:
        result: list[list[float]] = []
        for text in texts:
            seed = int(hashlib.md5(text.encode()).hexdigest(), 16) % (2**31)
            vec = [(((seed + i) % 100) / 100.0) for i in range(8)]
            result.append(vec)
        return result
