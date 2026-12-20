"""Citation enforcement: every sentence in the answer must cite a [N] reference."""

from __future__ import annotations

import re

from src.generation.models import CitationCheck

_TAG_RE = re.compile(r"\[(\d+)\]")
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


def enforce_citations(answer: str) -> CitationCheck:
    sentences = _SENTENCE_SPLIT.split(answer.strip())
    cited_refs: set[int] = set()
    all_cited = True

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        tags = _TAG_RE.findall(sentence)
        if not tags:
            all_cited = False
        else:
            cited_refs.update(int(t) for t in tags)

    return CitationCheck(ok=all_cited, cited_refs=cited_refs)
