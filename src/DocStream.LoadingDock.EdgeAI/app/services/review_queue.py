import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from app.config import settings
from app.models.schemas import ReviewQueueItem


class ReviewQueue:
    def __init__(self, queue_dir: Path | None = None) -> None:
        self.queue_dir = queue_dir or settings.review_queue_dir
        self.approved_dir = self.queue_dir / "approved"
        self.rejected_dir = self.queue_dir / "rejected"
        self._ensure_dirs()

    def _ensure_dirs(self) -> None:
        for directory in (self.queue_dir, self.approved_dir, self.rejected_dir):
            directory.mkdir(parents=True, exist_ok=True)

    def enqueue(
        self,
        parsed: dict[str, Any],
        raw_ocr_text: str,
        confidence: float,
        source: Literal["rtsp", "http", "folder", "webcam", "video", "youtube"],
    ) -> str:
        item_id = str(uuid.uuid4())
        item = ReviewQueueItem(
            id=item_id,
            parsed=parsed,
            rawOcrText=raw_ocr_text,
            confidence=confidence,
            source=source,
            createdAt=datetime.now(timezone.utc).isoformat(),
        )
        path = self.queue_dir / f"{item_id}.json"
        path.write_text(item.model_dump_json(by_alias=True, indent=2), encoding="utf-8")
        return item_id

    def list_pending(self) -> list[ReviewQueueItem]:
        items: list[ReviewQueueItem] = []
        for path in sorted(self.queue_dir.glob("*.json")):
            items.append(ReviewQueueItem.model_validate_json(path.read_text(encoding="utf-8")))
        return items

    def depth(self) -> int:
        return len(list(self.queue_dir.glob("*.json")))

    def get(self, item_id: str) -> ReviewQueueItem | None:
        path = self.queue_dir / f"{item_id}.json"
        if not path.exists():
            return None
        return ReviewQueueItem.model_validate_json(path.read_text(encoding="utf-8"))

    def move(self, item_id: str, destination: Literal["approved", "rejected"]) -> ReviewQueueItem | None:
        source = self.queue_dir / f"{item_id}.json"
        if not source.exists():
            return None
        target_dir = self.approved_dir if destination == "approved" else self.rejected_dir
        item = ReviewQueueItem.model_validate_json(source.read_text(encoding="utf-8"))
        shutil.move(str(source), str(target_dir / source.name))
        return item


review_queue = ReviewQueue()
