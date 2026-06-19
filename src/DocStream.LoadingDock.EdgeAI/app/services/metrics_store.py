import threading
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from app.config import settings
from app.services.file_queue import file_queue
from app.services.review_queue import review_queue


@dataclass
class MetricsSnapshot:
    ocr_engine: str = ""
    ocr_last_duration_ms: float = 0.0
    ocr_total_count: int = 0
    ocr_low_confidence_count: int = 0
    queue_depth: int = 0
    failed_queue_depth: int = 0
    review_queue_depth: int = 0
    rtsp_connected: bool = False
    rtsp_frames_processed: int = 0
    rtsp_frames_skipped: int = 0
    rtsp_reconnect_count: int = 0
    last_error: str | None = None
    last_error_at: str | None = None


class MetricsStore:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._data = MetricsSnapshot(ocr_engine=settings.ocr_engine)

    def record_ocr(self, duration_ms: float, confidence: float) -> None:
        with self._lock:
            self._data.ocr_last_duration_ms = duration_ms
            self._data.ocr_total_count += 1
            if confidence < settings.ocr_min_confidence:
                self._data.ocr_low_confidence_count += 1

    def record_error(self, message: str) -> None:
        with self._lock:
            self._data.last_error = message
            self._data.last_error_at = datetime.now(timezone.utc).isoformat()

    def set_rtsp_connected(self, connected: bool) -> None:
        with self._lock:
            self._data.rtsp_connected = connected

    def increment_rtsp_processed(self) -> None:
        with self._lock:
            self._data.rtsp_frames_processed += 1

    def increment_rtsp_skipped(self) -> None:
        with self._lock:
            self._data.rtsp_frames_skipped += 1

    def increment_rtsp_reconnect(self) -> None:
        with self._lock:
            self._data.rtsp_reconnect_count += 1

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            failed_depth = len(list(file_queue.failed_dir.glob("*.json"))) if file_queue.failed_dir.exists() else 0
            return {
                "ocrEngine": settings.ocr_engine,
                "ocrLastDurationMs": self._data.ocr_last_duration_ms,
                "ocrTotalCount": self._data.ocr_total_count,
                "ocrLowConfidenceCount": self._data.ocr_low_confidence_count,
                "queueDepth": file_queue.depth(),
                "failedQueueDepth": failed_depth,
                "reviewQueueDepth": review_queue.depth(),
                "rtspConnected": self._data.rtsp_connected,
                "rtspFramesProcessed": self._data.rtsp_frames_processed,
                "rtspFramesSkipped": self._data.rtsp_frames_skipped,
                "rtspReconnectCount": self._data.rtsp_reconnect_count,
                "lastError": self._data.last_error,
                "lastErrorAt": self._data.last_error_at,
            }


metrics_store = MetricsStore()
