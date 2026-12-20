"""POST /ingest route."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends

from src.api.deps import get_embedder, get_vector_store
from src.ingestion.models import IngestRequest, IngestResponse
from src.ingestion.service import IngestionService

router = APIRouter()


@router.post("/ingest", response_model=IngestResponse, status_code=200)
async def ingest(
    request: IngestRequest,
    embedder: Annotated[Any, Depends(get_embedder)],
    vector_store: Annotated[Any, Depends(get_vector_store)],
) -> IngestResponse:
    service = IngestionService()
    return await service.ingest(request, embedder, vector_store)
