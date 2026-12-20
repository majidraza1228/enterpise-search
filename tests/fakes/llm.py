"""FakeLLMClient — returns a configurable canned answer."""

from __future__ import annotations


class FakeLLMClient:
    def __init__(self, answer: str = "The answer is here [1].") -> None:
        self._answer = answer

    async def complete(self, prompt: str, model: str) -> str:
        return self._answer
