from typing import Any

from fastapi import APIRouter, HTTPException

from app.models.schemas import OcrForwardResponse, ReviewQueueItem
from app.services.review_queue import review_queue
from app.services.scan_pipeline import forward_or_queue_scanned_load

router = APIRouter(prefix="/review-queue", tags=["review"])


@router.get("", response_model=list[ReviewQueueItem])
async def list_review_queue() -> list[ReviewQueueItem]:
    return review_queue.list_pending()


@router.post("/{item_id}/approve", response_model=OcrForwardResponse)
async def approve_review_item(item_id: str) -> OcrForwardResponse:
    item = review_queue.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Review item not found.")

    forward_status, queue_id, api_response = await forward_or_queue_scanned_load(item.parsed)
    review_queue.move(item_id, "approved")

    return OcrForwardResponse(
        rawOcrText=item.raw_ocr_text,
        parsed=item.parsed,
        confidence=item.confidence,
        forwardStatus=forward_status,
        queueId=queue_id,
        apiResponse=api_response,
    )


@router.post("/{item_id}/reject")
async def reject_review_item(item_id: str) -> dict[str, Any]:
    item = review_queue.move(item_id, "rejected")
    if item is None:
        raise HTTPException(status_code=404, detail="Review item not found.")
    return {"id": item_id, "status": "rejected"}
