import time
from typing import Any, Literal

from app.config import settings
from app.services.api_client import ApiUnavailableError, api_client
from app.services.barcode_reader import read_barcodes
from app.services.file_queue import file_queue
from app.services.image_preprocessor import PreprocessProfile
from app.services.label_roi import extract_roi_crops
from app.services.metrics_store import metrics_store
from app.services.ocr_engine import get_ocr_engine
from app.services.parsers import ParseError, ParseMode, parse_pallet_text
from app.services.review_queue import review_queue

SceneSource = Literal["rtsp", "http", "folder", "webcam", "video", "youtube"]


def _parse_mode_for_source(source: SceneSource) -> ParseMode:
    return "label" if source in {"video", "youtube", "webcam", "rtsp"} else "strict"


def _profile_for_source(source: SceneSource) -> PreprocessProfile:
    if source in {"video", "youtube"}:
        return "video"
    if source == "webcam":
        return "webcam"
    return "default"


def _use_scene_pipeline(source: SceneSource) -> bool:
    return source in {"video", "youtube", "webcam", "rtsp"}


def to_scanned_load_payload(parsed, raw_text: str) -> dict[str, Any]:
    return {
        "shipmentNumber": parsed.shipment_number,
        "productCode": parsed.product_code,
        "batchNumber": parsed.batch_number,
        "quantity": parsed.quantity,
        "cameraId": parsed.camera_id,
        "rawOcrText": raw_text,
    }


async def forward_or_queue_scanned_load(payload: dict[str, Any]) -> tuple[str, str | None, dict[str, Any] | None]:
    try:
        response = await api_client.create_scanned_load(payload)
        return "sent", None, response
    except ApiUnavailableError:
        queue_id = file_queue.enqueue("scanned_load", payload)
        return "queued", queue_id, None


def _merge_text(ocr_text: str, barcode_values: list[str]) -> str:
    parts = [ocr_text.strip()] if ocr_text.strip() else []
    parts.extend(value for value in barcode_values if value not in parts)
    return "\n".join(parts)


def _run_ocr_on_image(
    image_bytes: bytes,
    *,
    filename: str | None,
    mock_text: str | None,
    source: SceneSource,
) -> tuple[str, float, str]:
    profile = _profile_for_source(source)
    use_scene = _use_scene_pipeline(source)
    engine = get_ocr_engine(for_video=source in {"video", "youtube"})

    if use_scene:
        ocr_result = engine.extract_best(
            image_bytes,
            mock_text=mock_text,
            filename=filename,
            upscale=True,
            profile=profile,
        )
    else:
        ocr_result = engine.extract(
            image_bytes,
            mock_text=mock_text,
            filename=filename,
            upscale=False,
            profile=profile,
        )

    barcode_values: list[str] = []
    if use_scene:
        for crop in extract_roi_crops(image_bytes):
            barcode_values.extend(read_barcodes(crop.image_bytes))

    merged = _merge_text(ocr_result.text, barcode_values)
    return merged, ocr_result.confidence, ocr_result.text


async def process_pallet_image(
    image_bytes: bytes,
    *,
    filename: str | None = None,
    shipment_number: str | None = None,
    batch_number: str | None = None,
    camera_id: str | None = None,
    mock_text: str | None = None,
    source: SceneSource = "http",
    force_forward: bool = False,
) -> dict[str, Any]:
    resolved_camera_id = camera_id or settings.default_camera_id
    parse_mode = _parse_mode_for_source(source)
    use_scene = _use_scene_pipeline(source)

    started = time.perf_counter()
    best_text = ""
    best_confidence = 0.0
    best_raw_ocr = ""
    best_roi = "full"
    last_parse_error: ParseError | None = None

    candidates: list[tuple[str, bytes]] = [("full", image_bytes)]
    if use_scene:
        candidates = [(crop.name, crop.image_bytes) for crop in extract_roi_crops(image_bytes)] or candidates

    for roi_name, candidate_bytes in candidates:
        merged_text, confidence, raw_ocr = _run_ocr_on_image(
            candidate_bytes,
            filename=filename,
            mock_text=mock_text,
            source=source,
        )
        if len(merged_text.strip()) > len(best_text.strip()):
            best_text = merged_text
            best_confidence = confidence
            best_raw_ocr = raw_ocr
            best_roi = roi_name

        try:
            parsed = parse_pallet_text(
                merged_text,
                shipment_number=shipment_number,
                batch_number=batch_number,
                camera_id=resolved_camera_id,
                parse_mode=parse_mode,
            )
            best_text = merged_text
            best_confidence = confidence
            best_raw_ocr = raw_ocr
            best_roi = roi_name
            duration_ms = (time.perf_counter() - started) * 1000
            metrics_store.record_ocr(duration_ms, best_confidence)
            payload = to_scanned_load_payload(parsed, merged_text)
            result = await _finalize_payload(
                payload,
                raw_text=merged_text,
                confidence=best_confidence,
                force_forward=force_forward,
                source=source,
            )
            result["roiName"] = best_roi
            return result
        except ParseError as exc:
            last_parse_error = exc

    duration_ms = (time.perf_counter() - started) * 1000
    metrics_store.record_ocr(duration_ms, best_confidence)

    if last_parse_error is not None:
        last_parse_error.raw_text = best_text or last_parse_error.raw_text
        raise last_parse_error

    raise ParseError("Could not parse fields from OCR output.", best_text)


async def _finalize_payload(
    payload: dict[str, Any],
    *,
    raw_text: str,
    confidence: float,
    force_forward: bool,
    source: SceneSource,
) -> dict[str, Any]:
    if not force_forward and confidence < settings.ocr_min_confidence:
        review_id = review_queue.enqueue(payload, raw_text, confidence, source)
        return {
            "rawOcrText": raw_text,
            "parsed": payload,
            "confidence": confidence,
            "forwardStatus": "review",
            "queueId": review_id,
            "apiResponse": None,
        }

    forward_status, queue_id, api_response = await forward_or_queue_scanned_load(payload)
    return {
        "rawOcrText": raw_text,
        "parsed": payload,
        "confidence": confidence,
        "forwardStatus": forward_status,
        "queueId": queue_id,
        "apiResponse": api_response,
    }


def extract_shipment_from_filename(filename: str | None) -> str | None:
    if not filename:
        return None
    from app.services.parsers import SHIPMENT_PATTERN

    match = SHIPMENT_PATTERN.search(filename)
    return match.group(0) if match else None
