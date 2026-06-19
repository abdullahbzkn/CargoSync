from fastapi import APIRouter

from app.models.schemas import HealthResponse
from app.services.api_client import api_client
from app.services.file_queue import file_queue

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    api_reachable = await api_client.check_health()
    return HealthResponse(
        status="ok",
        apiReachable=api_reachable,
        queueDepth=file_queue.depth(),
    )
