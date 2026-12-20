"""GET /evals/{dataset}/metrics route."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from src.api.deps import get_settings
from src.api.settings import Settings
from src.evals.models import EvalMetricsResponse
from src.evals.runner import run_eval

router = APIRouter()


@router.get("/evals/{dataset}/metrics", response_model=EvalMetricsResponse, status_code=200)
async def eval_metrics(
    dataset: str,
    settings: Annotated[Settings, Depends(get_settings)],
) -> EvalMetricsResponse | JSONResponse:
    if not settings.eval_dataset_path:
        return JSONResponse(
            status_code=404,
            content={
                "error": "DATASET_NOT_FOUND",
                "detail": f"dataset '{dataset}' is not configured",
            },
        )
    try:
        return run_eval(settings.eval_dataset_path, dataset)
    except FileNotFoundError:
        return JSONResponse(
            status_code=404,
            content={
                "error": "DATASET_NOT_FOUND",
                "detail": f"dataset '{dataset}' is not configured",
            },
        )
