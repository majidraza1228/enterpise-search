"""No-op span helper. Never raises."""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager


@contextmanager
def request_span(name: str, **attributes: object) -> Generator[None, None, None]:
    yield
