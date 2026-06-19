import asyncio
import logging

from app.config import settings
from app.services.api_client import ApiUnavailableError, api_client
from app.services.file_queue import file_queue

logger = logging.getLogger(__name__)


async def flush_queue_once() -> int:
    if not await api_client.check_health():
        return 0

    processed_count = 0
    for item in file_queue.list_pending():
        try:
            if item.type == "expected_load":
                await api_client.create_expected_load(item.payload)
            elif item.type == "scanned_load":
                await api_client.create_scanned_load(item.payload)
            else:
                logger.warning("Unknown queue item type: %s", item.type)
                file_queue.mark_failed(item)
                continue

            file_queue.mark_processed(item.id)
            processed_count += 1
        except ApiUnavailableError:
            break
        except Exception:
            logger.exception("Failed to process queue item %s", item.id)
            if item.retry_count + 1 >= settings.max_queue_retries:
                file_queue.mark_failed(item)
            else:
                file_queue.update_retry(item)

    return processed_count


async def queue_flush_worker(stop_event: asyncio.Event) -> None:
    await flush_queue_once()

    while not stop_event.is_set():
        try:
            await asyncio.wait_for(
                stop_event.wait(),
                timeout=settings.queue_flush_interval_seconds,
            )
        except asyncio.TimeoutError:
            count = await flush_queue_once()
            if count:
                logger.info("Flushed %s queued item(s) to API", count)
