import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path

from app.config import settings
from app.models.schemas import QueueItem


class FileQueue:
    def __init__(self, queue_dir: Path | None = None) -> None:
        self.queue_dir = queue_dir or settings.queue_dir
        self.processed_dir = self.queue_dir / "processed"
        self.failed_dir = self.queue_dir / "failed"
        self._ensure_dirs()

    def _ensure_dirs(self) -> None:
        for directory in (self.queue_dir, self.processed_dir, self.failed_dir):
            directory.mkdir(parents=True, exist_ok=True)

    def enqueue(self, item_type: str, payload: dict) -> str:
        item_id = str(uuid.uuid4())
        item = QueueItem(
            id=item_id,
            type=item_type,
            payload=payload,
            created_at=datetime.now(timezone.utc).isoformat(),
            retry_count=0,
        )
        path = self.queue_dir / f"{item_id}.json"
        path.write_text(item.model_dump_json(indent=2), encoding="utf-8")
        return item_id

    def list_pending(self) -> list[QueueItem]:
        items: list[QueueItem] = []
        for path in sorted(self.queue_dir.glob("*.json")):
            item = QueueItem.model_validate_json(path.read_text(encoding="utf-8"))
            items.append(item)
        return items

    def depth(self) -> int:
        return len(list(self.queue_dir.glob("*.json")))

    def mark_processed(self, item_id: str) -> None:
        source = self.queue_dir / f"{item_id}.json"
        if not source.exists():
            return
        destination = self.processed_dir / source.name
        shutil.move(str(source), str(destination))

    def mark_failed(self, item: QueueItem) -> None:
        source = self.queue_dir / f"{item.id}.json"
        if not source.exists():
            return
        destination = self.failed_dir / source.name
        shutil.move(str(source), str(destination))

    def update_retry(self, item: QueueItem) -> None:
        source = self.queue_dir / f"{item.id}.json"
        if not source.exists():
            return
        updated = item.model_copy(update={"retry_count": item.retry_count + 1})
        source.write_text(updated.model_dump_json(indent=2), encoding="utf-8")


file_queue = FileQueue()
