"""POST /ask route."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from src.api.deps import get_embedder, get_llm_client, get_reranker, get_settings, get_vector_store
from src.api.settings import Settings
from src.generation.models import AskRequest, AskResponse
from src.generation.service import AskService
from src.ingestion.models import SOURCE_TYPES

router = APIRouter()


@router.post("/ask", response_model=AskResponse, status_code=200)
async def ask(
    request: AskRequest,
    embedder: Annotated[Any, Depends(get_embedder)],
    vector_store: Annotated[Any, Depends(get_vector_store)],
    reranker: Annotated[Any, Depends(get_reranker)],
    llm_client: Annotated[Any, Depends(get_llm_client)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AskResponse | JSONResponse:
    if request.domain is not None and request.domain not in SOURCE_TYPES:
        return JSONResponse(
            status_code=400,
            content={
                "error": "INVALID_DOMAIN",
                "detail": f"source_type '{request.domain}' is not recognised",
            },
        )
    service = AskService()
    return await service.ask(
        request, embedder, vector_store, reranker, llm_client, settings.anthropic_model
    )
