from typing import Any

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.models.schemas import OcrForwardResponse, OcrInvoiceItemResult, OcrInvoiceMultiResponse
from app.services.api_client import ApiUnavailableError, api_client
from app.services.file_queue import file_queue
from app.services.ocr_engine import get_ocr_engine
from app.services.parsers import ParseError, parse_invoice_text
from app.services.scan_pipeline import process_pallet_image

router = APIRouter(prefix="/ocr", tags=["ocr"])


async def _read_image(file: UploadFile) -> tuple[bytes, str | None]:
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Image file is empty.")
    return content, file.filename


def _to_camel_case_load(parsed) -> dict[str, Any]:
    return {
        "shipmentNumber": parsed.shipment_number,
        "productCode": parsed.product_code,
        "batchNumber": parsed.batch_number,
        "quantity": parsed.quantity,
    }


async def _forward_or_queue(item_type: str, payload: dict[str, Any]) -> tuple[str, str | None, dict[str, Any] | None]:
    try:
        if item_type == "expected_load":
            response = await api_client.create_expected_load(payload)
        else:
            response = await api_client.create_scanned_load(payload)
        return "sent", None, response
    except ApiUnavailableError:
        queue_id = file_queue.enqueue(item_type, payload)
        return "queued", queue_id, None


@router.post("/invoice", response_model=OcrInvoiceMultiResponse)
async def ocr_invoice(
    file: UploadFile = File(...),
    mock_text: str | None = Form(default=None),
) -> OcrInvoiceMultiResponse:
    image_bytes, filename = await _read_image(file)
    ocr_engine = get_ocr_engine()

    try:
        ocr_result = ocr_engine.extract(image_bytes, mock_text=mock_text, filename=filename)
        raw_text = ocr_result.text
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    try:
        parsed_items = parse_invoice_text(raw_text)
    except ParseError as exc:
        raise HTTPException(
            status_code=422,
            detail={"message": str(exc), "rawOcrText": exc.raw_text},
        ) from exc

    results: list[OcrInvoiceItemResult] = []
    for parsed in parsed_items:
        payload = _to_camel_case_load(parsed)
        forward_status, queue_id, api_response = await _forward_or_queue("expected_load", payload)
        results.append(
            OcrInvoiceItemResult(
                parsed=payload,
                forwardStatus=forward_status,
                queueId=queue_id,
                apiResponse=api_response,
            )
        )

    return OcrInvoiceMultiResponse(
        rawOcrText=raw_text,
        itemCount=len(results),
        items=results,
    )


@router.post("/pallet", response_model=OcrForwardResponse)
async def ocr_pallet(
    file: UploadFile = File(...),
    shipment_number: str | None = Form(default=None),
    batch_number: str | None = Form(default=None),
    camera_id: str | None = Form(default=None),
    mock_text: str | None = Form(default=None),
    source: str | None = Form(default="http"),
) -> OcrForwardResponse:
    image_bytes, filename = await _read_image(file)
    resolved_source = source if source in {"http", "webcam", "video", "youtube", "folder", "rtsp"} else "http"

    try:
        result = await process_pallet_image(
            image_bytes,
            filename=filename,
            shipment_number=shipment_number,
            batch_number=batch_number,
            camera_id=camera_id,
            mock_text=mock_text,
            source=resolved_source,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ParseError as exc:
        raise HTTPException(
            status_code=422,
            detail={"message": str(exc), "rawOcrText": exc.raw_text},
        ) from exc

    return OcrForwardResponse(**result)
