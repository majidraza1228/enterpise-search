"""Prompt builder: numbered-chunk format for citation-enforced generation."""

from __future__ import annotations


def build_prompt(question: str, chunks: list[dict[str, object]]) -> str:
    refs = ""
    for i, chunk in enumerate(chunks, 1):
        refs += f"\n[{i}] {chunk.get('title', '')}\n{chunk.get('excerpt', '')}\n"

    return (
        "Answer the question using only the references below. "
        "Every sentence in your answer MUST cite at least one reference as [N] "
        "(e.g. [1], [2]). Do not include sentences without a citation.\n\n"
        f"References:{refs}\n"
        f"Question: {question}\n\n"
        "Answer:"
    )
