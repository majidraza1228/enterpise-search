"""IngestionService: chunk → embed → upsert."""

from __future__ import annotations

from src.ingestion.chunker import chunk_document
from src.ingestion.models import IngestRequest, IngestResponse


class IngestionService:
    async def ingest(
        self,
        request: IngestRequest,
        embedder: object,
        vector_store: object,
    ) -> IngestResponse:
        chunks = chunk_document(
            source_type=request.source_type,
            title=request.title,
            content=request.content,
            doc_id=request.doc_id,
            metadata=request.metadata,
        )
        texts = [c.content for c in chunks]
        vectors = await embedder.embed(texts)  # type: ignore[union-attr]
        chunk_dicts: list[dict[str, object]] = [
            {
                "chunk_id": c.chunk_id,
                "doc_id": c.doc_id,
                "source_type": c.source_type,
                "title": c.title,
                "content": c.content,
            }
            for c in chunks
        ]
        await vector_store.upsert(chunk_dicts, vectors)  # type: ignore[union-attr]
        return IngestResponse(doc_id=request.doc_id, chunk_count=len(chunks))
