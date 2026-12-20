"""AskService: embed → retrieve → rerank → generate → enforce citations."""

from __future__ import annotations

import time

from src.generation.citations import enforce_citations
from src.generation.models import AskRequest, AskResponse, Citation
from src.generation.prompt import build_prompt


class AskService:
    async def ask(
        self,
        request: AskRequest,
        embedder: object,
        vector_store: object,
        reranker: object,
        llm_client: object,
        model: str,
    ) -> AskResponse:
        start = time.monotonic()

        vectors = await embedder.embed([request.question])  # type: ignore[union-attr]
        query_vector: list[float] = vectors[0]

        candidates = await vector_store.hybrid_search(  # type: ignore[union-attr]
            query_vector, request.question, request.top_k, request.domain
        )

        reranked = await reranker.rerank(  # type: ignore[union-attr]
            request.question, candidates, request.rerank_top_n
        )

        prompt = build_prompt(request.question, reranked)
        raw_answer = await llm_client.complete(prompt, model)  # type: ignore[union-attr]

        check = enforce_citations(raw_answer)
        latency_ms = max(1, int((time.monotonic() - start) * 1000))

        if not check.ok:
            return AskResponse(
                answer=None,
                citations=[],
                citation_incomplete=True,
                latency_ms=latency_ms,
            )

        citations: list[Citation] = []
        for ref in sorted(check.cited_refs):
            idx = ref - 1
            if 0 <= idx < len(reranked):
                chunk = reranked[idx]
                citations.append(
                    Citation(
                        ref=ref,
                        chunk_id=str(chunk["chunk_id"]),
                        doc_id=str(chunk["doc_id"]),
                        source_type=str(chunk["source_type"]),
                        title=str(chunk["title"]),
                        excerpt=str(chunk["excerpt"]),
                        score=float(chunk["score"]),
                    )
                )

        return AskResponse(
            answer=raw_answer,
            citations=citations,
            citation_incomplete=False,
            latency_ms=latency_ms,
        )
