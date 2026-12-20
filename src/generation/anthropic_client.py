"""Anthropic Claude adapter."""

from __future__ import annotations

import asyncio
import logging

import anthropic
from anthropic.types import TextBlock

logger = logging.getLogger(__name__)


class AnthropicLLMClient:
    def __init__(self, api_key: str, model: str) -> None:
        self._client = anthropic.Anthropic(api_key=api_key)
        self._default_model = model

    async def complete(self, prompt: str, model: str) -> str:
        def _call() -> str:
            message = self._client.messages.create(
                model=model,
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}],
            )
            for block in message.content:
                if isinstance(block, TextBlock):
                    return block.text
            return ""

        return await asyncio.to_thread(_call)
