from typing import Any, Literal

from pydantic import BaseModel, Field


class ParsedLoadData(BaseModel):
    shipment_number: str = Field(alias="shipmentNumber")
    product_code: str = Field(alias="productCode")
    batch_number: str = Field(alias="batchNumber")
    quantity: float

    model_config = {"populate_by_name": True}


class ParsedPalletData(ParsedLoadData):
    camera_id: str = Field(alias="cameraId")
    raw_ocr_text: str = Field(alias="rawOcrText")

    model_config = {"populate_by_name": True}


class OcrForwardResponse(BaseModel):
    raw_ocr_text: str = Field(alias="rawOcrText")
    parsed: dict[str, Any]
    confidence: float = 1.0
    forward_status: Literal["sent", "queued", "review"] = Field(alias="forwardStatus")
    queue_id: str | None = Field(default=None, alias="queueId")
    api_response: dict[str, Any] | None = Field(default=None, alias="apiResponse")

    model_config = {"populate_by_name": True, "by_alias": True}


class OcrInvoiceItemResult(BaseModel):
    parsed: dict[str, Any]
    forward_status: Literal["sent", "queued"] = Field(alias="forwardStatus")
    queue_id: str | None = Field(default=None, alias="queueId")
    api_response: dict[str, Any] | None = Field(default=None, alias="apiResponse")

    model_config = {"populate_by_name": True, "by_alias": True}


class OcrInvoiceMultiResponse(BaseModel):
    raw_ocr_text: str = Field(alias="rawOcrText")
    item_count: int = Field(alias="itemCount")
    items: list[OcrInvoiceItemResult]

    model_config = {"populate_by_name": True, "by_alias": True}


class HealthResponse(BaseModel):
    status: str
    api_reachable: bool = Field(alias="apiReachable")
    queue_depth: int = Field(alias="queueDepth")

    model_config = {"populate_by_name": True, "by_alias": True}


class QueueItem(BaseModel):
    id: str
    type: Literal["expected_load", "scanned_load"]
    payload: dict[str, Any]
    created_at: str
    retry_count: int = 0


class ReviewQueueItem(BaseModel):
    id: str
    parsed: dict[str, Any]
    raw_ocr_text: str = Field(alias="rawOcrText")
    confidence: float
    source: Literal["rtsp", "http", "folder", "webcam", "video", "youtube"]
    created_at: str = Field(alias="createdAt")

    model_config = {"populate_by_name": True, "by_alias": True}


class DemoJobAcceptedResponse(BaseModel):
    job_id: str = Field(alias="jobId")
    status: str

    model_config = {"populate_by_name": True, "by_alias": True}


class DemoJobResponse(BaseModel):
    job_id: str = Field(alias="jobId")
    type: Literal["video", "youtube"]
    status: Literal["pending", "running", "completed", "failed"]
    created_at: str = Field(alias="createdAt")
    frames_processed: int = Field(alias="framesProcessed")
    total_frames: int = Field(alias="totalFrames")
    progress: float = 0.0
    results: list[dict[str, Any]] = Field(default_factory=list)
    error: str | None = None

    model_config = {"populate_by_name": True, "by_alias": True}


class MetricsResponse(BaseModel):
    ocr_engine: str = Field(alias="ocrEngine")
    ocr_last_duration_ms: float = Field(alias="ocrLastDurationMs")
    ocr_total_count: int = Field(alias="ocrTotalCount")
    ocr_low_confidence_count: int = Field(alias="ocrLowConfidenceCount")
    queue_depth: int = Field(alias="queueDepth")
    failed_queue_depth: int = Field(alias="failedQueueDepth")
    review_queue_depth: int = Field(alias="reviewQueueDepth")
    rtsp_connected: bool = Field(alias="rtspConnected")
    rtsp_frames_processed: int = Field(alias="rtspFramesProcessed")
    rtsp_frames_skipped: int = Field(alias="rtspFramesSkipped")
    rtsp_reconnect_count: int = Field(alias="rtspReconnectCount")
    last_error: str | None = Field(default=None, alias="lastError")
    last_error_at: str | None = Field(default=None, alias="lastErrorAt")

    model_config = {"populate_by_name": True, "by_alias": True}
