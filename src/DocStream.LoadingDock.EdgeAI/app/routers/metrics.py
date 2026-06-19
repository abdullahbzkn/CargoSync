from fastapi import APIRouter, HTTPException

from app.models.schemas import MetricsResponse
from app.services.metrics_store import metrics_store

router = APIRouter(tags=["metrics"])


@router.get("/metrics", response_model=MetricsResponse)
async def metrics() -> MetricsResponse:
    return MetricsResponse(**metrics_store.snapshot())
