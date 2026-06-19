import asyncio
import logging
import shutil
from pathlib import Path

from app.config import settings
from app.services.parsers import ParseError
from app.services.scan_pipeline import extract_shipment_from_filename, process_pallet_image

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


class FolderWatcher:
    def __init__(self, watch_dir: Path | None = None) -> None:
        self.watch_dir = watch_dir or settings.camera_watch_dir
        self.processed_dir = self.watch_dir / "processed"
        self._seen: set[str] = set()

    def _ensure_dirs(self) -> None:
        self.watch_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)

    def _list_candidates(self) -> list[Path]:
        return sorted(
            path
            for path in self.watch_dir.iterdir()
            if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
        )

    async def process_once(self) -> int:
        self._ensure_dirs()
        processed_count = 0

        for path in self._list_candidates():
            key = str(path.resolve())
            if key in self._seen:
                continue

            self._seen.add(key)
            try:
                image_bytes = path.read_bytes()
                shipment_number = extract_shipment_from_filename(path.name)
                result = await process_pallet_image(
                    image_bytes,
                    filename=path.name,
                    shipment_number=shipment_number,
                    source="folder",
                )
                destination = self.processed_dir / path.name
                shutil.move(str(path), str(destination))
                processed_count += 1
                logger.info(
                    "Folder watcher processed %s -> %s",
                    path.name,
                    result.get("forwardStatus"),
                )
            except ParseError as exc:
                logger.warning("Folder watcher parse failed for %s: %s", path.name, exc)
            except Exception:
                logger.exception("Folder watcher failed for %s", path.name)
            finally:
                self._seen.discard(key)

        return processed_count


async def folder_watch_worker(stop_event: asyncio.Event) -> None:
    if not settings.camera_watch_enabled:
        logger.info("Folder watcher disabled")
        return

    watcher = FolderWatcher()
    logger.info("Folder watcher started on %s", watcher.watch_dir)

    while not stop_event.is_set():
        try:
            count = await watcher.process_once()
            if count:
                logger.info("Folder watcher processed %s file(s)", count)
        except Exception:
            logger.exception("Folder watcher iteration failed")

        try:
            await asyncio.wait_for(
                stop_event.wait(),
                timeout=settings.camera_watch_interval_seconds,
            )
        except asyncio.TimeoutError:
            continue
