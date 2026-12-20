"""Source-type-aware document chunker."""

from __future__ import annotations

import re

from src.ingestion.models import Chunk

_WINDOW = 512
_OVERLAP = 128


def _sliding_window(
    text: str, doc_id: str, source_type: str, title: str, metadata: dict[str, str]
) -> list[Chunk]:
    words = text.split()
    if not words:
        return []
    chunks: list[Chunk] = []
    start = 0
    idx = 0
    while start < len(words):
        end = min(start + _WINDOW, len(words))
        chunk_text = " ".join(words[start:end])
        chunks.append(
            Chunk(
                chunk_id=f"{doc_id}-chunk-{idx}",
                doc_id=doc_id,
                source_type=source_type,
                title=title,
                content=chunk_text,
                chunk_index=idx,
                metadata=metadata,
            )
        )
        idx += 1
        if end == len(words):
            break
        start = end - _OVERLAP
    return chunks


def _make_chunks(
    raw: list[str], doc_id: str, source_type: str, title: str, metadata: dict[str, str]
) -> list[Chunk]:
    return [
        Chunk(
            chunk_id=f"{doc_id}-chunk-{i}",
            doc_id=doc_id,
            source_type=source_type,
            title=title,
            content=part.strip(),
            chunk_index=i,
            metadata=metadata,
        )
        for i, part in enumerate(raw)
        if part.strip()
    ]


def chunk_document(
    source_type: str,
    title: str,
    content: str,
    doc_id: str,
    metadata: dict[str, str],
) -> list[Chunk]:
    if source_type == "slack":
        raw = [content]
    elif source_type == "email":
        raw = [p for p in content.split("\n\n") if p.strip()]
    elif source_type == "jira":
        # split at Jira field boundaries
        raw = re.split(r"\n(?=Summary:|Description:|Comments?:)", content)
    elif source_type == "confluence":
        raw = re.split(r"\n(?=## )", content)
    elif source_type == "drive":
        raw = [p for p in content.split("\n\n") if p.strip()]
    else:
        return _sliding_window(content, doc_id, source_type, title, metadata)

    chunks = _make_chunks(raw, doc_id, source_type, title, metadata)
    if not chunks:
        # fallback: return at least one chunk
        chunks = [
            Chunk(
                chunk_id=f"{doc_id}-chunk-0",
                doc_id=doc_id,
                source_type=source_type,
                title=title,
                content=content,
                chunk_index=0,
                metadata=metadata,
            )
        ]
    return chunks
