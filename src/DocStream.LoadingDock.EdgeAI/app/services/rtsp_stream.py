import asyncio
import logging
import threading
import time

import cv2

from app.config import settings
from app.services.metrics_store import metrics_store
from app.services.parsers import ParseError
from app.services.scan_pipeline import process_pallet_image

logger = logging.getLogger(__name__)


def _enqueue_frame(frame_queue: asyncio.Queue[bytes], frame_bytes: bytes) -> None:
    try:
        frame_queue.put_nowait(frame_bytes)
    except asyncio.QueueFull:
        metrics_store.increment_rtsp_skipped()


class RtspStreamProcessor:
    def __init__(self) -> None:
        self._frame_counter = 0
        self._processing = asyncio.Semaphore(1)

    def _read_loop(
        self,
        rtsp_url: str,
        loop: asyncio.AbstractEventLoop,
        frame_queue: asyncio.Queue[bytes],
        stop_flag: threading.Event,
    ) -> None:
        backoff = 1
        capture: cv2.VideoCapture | None = None

        while not stop_flag.is_set():
            try:
                if capture is None or not capture.isOpened():
                    if capture is not None:
                        capture.release()
                        metrics_store.increment_rtsp_reconnect()
                    capture = cv2.VideoCapture(rtsp_url)
                    if not capture.isOpened():
                        metrics_store.set_rtsp_connected(False)
                        raise RuntimeError(f"Cannot open RTSP stream: {rtsp_url}")

                    metrics_store.set_rtsp_connected(True)
                    backoff = 1

                success, frame = capture.read()
                if not success or frame is None:
                    metrics_store.set_rtsp_connected(False)
                    capture.release()
                    capture = None
                    raise RuntimeError("RTSP frame read failed")

                self._frame_counter += 1
                if self._frame_counter % settings.rtsp_frame_skip != 0:
                    metrics_store.increment_rtsp_skipped()
                    continue

                success, encoded = cv2.imencode(".jpg", frame)
                if not success:
                    metrics_store.increment_rtsp_skipped()
                    continue

                frame_bytes = encoded.tobytes()
                loop.call_soon_threadsafe(_enqueue_frame, frame_queue, frame_bytes)
            except Exception as exc:
                metrics_store.set_rtsp_connected(False)
                metrics_store.record_error(str(exc))
                logger.warning("RTSP read error: %s", exc)
                if capture is not None:
                    capture.release()
                    capture = None
                time.sleep(backoff)
                backoff = min(backoff * 2, settings.rtsp_reconnect_max_seconds)

        if capture is not None:
            capture.release()
        metrics_store.set_rtsp_connected(False)

    async def _process_frames(
        self,
        stop_event: asyncio.Event,
        frame_queue: asyncio.Queue[bytes],
        shipment_number: str | None,
    ) -> None:
        while not stop_event.is_set():
            try:
                frame_bytes = await asyncio.wait_for(frame_queue.get(), timeout=1.0)
            except asyncio.TimeoutError:
                continue

            if self._processing.locked():
                metrics_store.increment_rtsp_skipped()
                continue

            async with self._processing:
                try:
                    result = await process_pallet_image(
                        frame_bytes,
                        filename="rtsp_frame.jpg",
                        shipment_number=shipment_number,
                        camera_id=settings.default_camera_id,
                        source="rtsp",
                    )
                    metrics_store.increment_rtsp_processed()
                    logger.info("RTSP frame processed -> %s", result.get("forwardStatus"))
                except ParseError as exc:
                    metrics_store.record_error(str(exc))
                    logger.warning("RTSP frame parse failed: %s", exc)
                except Exception as exc:
                    metrics_store.record_error(str(exc))
                    logger.exception("RTSP frame processing failed: %s", exc)

    async def run(self, stop_event: asyncio.Event) -> None:
        rtsp_url = settings.rtsp_url.strip()
        if not rtsp_url:
            logger.info("RTSP stream disabled")
            return

        shipment_number = settings.rtsp_shipment_number.strip() or None
        frame_queue: asyncio.Queue[bytes] = asyncio.Queue(maxsize=settings.rtsp_queue_maxsize)
        thread_stop = threading.Event()
        loop = asyncio.get_running_loop()

        reader_future = loop.run_in_executor(
            None,
            self._read_loop,
            rtsp_url,
            loop,
            frame_queue,
            thread_stop,
        )
        processor_task = asyncio.create_task(self._process_frames(stop_event, frame_queue, shipment_number))

        try:
            await processor_task
        finally:
            thread_stop.set()
            await reader_future


async def rtsp_stream_worker(stop_event: asyncio.Event) -> None:
    processor = RtspStreamProcessor()
    await processor.run(stop_event)
