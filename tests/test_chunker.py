"""Unit tests for chunk_document — covers all source-type branches."""

from __future__ import annotations

from src.ingestion.chunker import chunk_document


def _make(source_type: str, content: str) -> list:
    return chunk_document(
        source_type=source_type,
        title="T",
        content=content,
        doc_id="d1",
        metadata={},
    )


def test_slack_one_chunk() -> None:
    chunks = _make("slack", "hello world thread message")
    assert len(chunks) == 1
    assert chunks[0].chunk_id == "d1-chunk-0"
    assert chunks[0].source_type == "slack"


def test_email_splits_on_double_newline() -> None:
    content = "From: alice\nSubject: Hi\n\nBody of message.\n\nSecond message here."
    chunks = _make("email", content)
    assert len(chunks) >= 2


def test_jira_splits_at_field_boundaries() -> None:
    content = "Summary: Fix login bug\nDescription: Users cannot login.\nComments: Investigating."
    chunks = _make("jira", content)
    assert len(chunks) >= 2


def test_drive_splits_on_paragraphs() -> None:
    content = "First paragraph.\n\nSecond paragraph.\n\nThird paragraph."
    chunks = _make("drive", content)
    assert len(chunks) == 3


def test_sliding_window_covers_else_branch() -> None:
    # source_type not in the five literals triggers _sliding_window
    long_text = " ".join([f"word{i}" for i in range(600)])
    chunks = _make("other", long_text)
    # 600 words with window=512 and overlap=128 → 2 chunks
    assert len(chunks) == 2
    assert chunks[0].chunk_id == "d1-chunk-0"
    assert chunks[1].chunk_id == "d1-chunk-1"


def test_sliding_window_short_text_one_chunk() -> None:
    chunks = _make("other", "just a few words")
    assert len(chunks) == 1


def test_empty_chunks_fallback() -> None:
    # Whitespace-only content forces fallback chunk
    chunks = _make("slack", "   ")
    assert len(chunks) == 1
    assert chunks[0].doc_id == "d1"
