"""POST /search route."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends

from src.api.deps import get_embedder, get_vector_store
from src.retrieval.models import SearchRequest

router = APIRouter()


@router.post("/search", status_code=200)
async def search(
    request: SearchRequest,
    embedder: Annotated[Any, Depends(get_embedder)],
    vector_store: Annotated[Any, Depends(get_vector_store)],
) -> dict[str, object]:
    vectors: list[list[float]] = await embedder.embed([request.query])
    results: list[dict[str, object]] = await vector_store.hybrid_search(
        vectors[0], request.query, request.top_k, request.domain
    )
    return {"data": results, "meta": {"total": len(results)}}
