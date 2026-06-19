import asyncio
import logging
import shutil
import subprocess
from pathlib import Path
from typing import Literal

import cv2

from app.config import settings
from app.services.demo_job_store import demo_job_store
from app.services.label_frame_selector import select_top_frames
from app.services.parsers import ParseError
from app.services.scan_pipeline import process_pallet_image

logger = logging.getLogger(__name__)

SourceType = Literal["video", "youtube"]
JPEG_ENCODE_PARAMS = [int(cv2.IMWRITE_JPEG_QUALITY), 92]


def _frame_interval_from_fps(fps: float, video_fps: float) -> int:
    if fps <= 0 or video_fps <= 0:
        return max(int(video_fps), 1)
    return max(int(round(video_fps / fps)), 1)


def _build_zero_frame_error(
    *,
    frames_scored: int,
    frames_selected: int,
    last_parse_error: ParseError | None,
    best_raw_ocr: str,
    best_sharpness: float,
) -> str:
    hint = "Panelde sevkiyat ve batch no girin; videoda etiket net ve kadrajda olsun."
    ocr_sample = best_raw_ocr.strip() or "(boş OCR)"
    if len(ocr_sample) > 120:
        ocr_sample = f"{ocr_sample[:120]}..."
    parse_detail = str(last_parse_error) if last_parse_error else "parse başarısız"
    return (
        f"0 kare parse edildi. {frames_scored} kare tarandı, {frames_selected} en net seçildi. "
        f"En iyi netlik={best_sharpness:.1f}. {parse_detail}. "
        f"OCR örneği: {ocr_sample!r}. {hint}"
    )


async def _process_video_file(
    video_path: Path,
    *,
    job_id: str,
    shipment_number: str | None,
    batch_number: str | None,
    fps: float,
    source: SourceType,
) -> None:
    demo_job_store.update(job_id, status="running")
    capture = cv2.VideoCapture(str(video_path))
    last_parse_error: ParseError | None = None
    best_raw_ocr = ""
    best_sharpness = 0.0

    try:
        if not capture.isOpened():
            raise ValueError(f"Cannot open video file: {video_path}")

        video_fps = capture.get(cv2.CAP_PROP_FPS) or 25.0
        frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        max_frames = int(settings.demo_max_video_duration_seconds * video_fps)
        if frame_count > 0:
            frame_count = min(frame_count, max_frames)

        interval = _frame_interval_from_fps(fps, video_fps)
        sampled_frames: list[tuple[int, object]] = []
        index = 0

        while True:
            success, frame = capture.read()
            if not success or frame is None:
                break
            if index >= max_frames:
                break
            if index % interval == 0:
                sampled_frames.append((index, frame))
            index += 1

        selected = select_top_frames(sampled_frames, top_n=settings.demo_video_top_frames)
        if selected:
            best_sharpness = max(item.sharpness for item in selected)

        demo_job_store.update(
            job_id,
            total_frames=len(selected) if selected else max(len(sampled_frames), 1),
        )

        processed = 0
        skipped = 0

        for scored in selected:
            success, encoded = cv2.imencode(".jpg", scored.frame, JPEG_ENCODE_PARAMS)
            if not success:
                continue
            try:
                result = await process_pallet_image(
                    encoded.tobytes(),
                    filename=f"{source}_frame_{scored.index}.jpg",
                    shipment_number=shipment_number,
                    batch_number=batch_number,
                    camera_id=settings.default_camera_id,
                    source=source,
                )
                result["frameIndex"] = scored.index
                result["sharpness"] = round(scored.sharpness, 2)
                demo_job_store.append_result(job_id, result)
                processed += 1
                demo_job_store.update(job_id, frames_processed=processed)
                raw_text = str(result.get("rawOcrText", ""))
                if len(raw_text.strip()) > len(best_raw_ocr.strip()):
                    best_raw_ocr = raw_text
            except ParseError as exc:
                last_parse_error = exc
                skipped += 1
                raw_text = exc.raw_text.strip()
                if len(raw_text) > len(best_raw_ocr.strip()):
                    best_raw_ocr = raw_text
                demo_job_store.append_result(
                    job_id,
                    {
                        "skipped": True,
                        "reason": str(exc),
                        "rawOcrText": exc.raw_text,
                        "frameIndex": scored.index,
                        "sharpness": round(scored.sharpness, 2),
                    },
                )
                logger.warning("Demo frame parse skipped (%s): %s", job_id, exc)

        metadata = {
            "framesScored": len(sampled_frames),
            "framesSelected": len(selected),
            "bestRawOcrText": best_raw_ocr,
            "bestSharpness": round(best_sharpness, 2),
        }
        demo_job_store.append_result(job_id, {"metadata": metadata})

        if processed >= 1:
            demo_job_store.update(job_id, status="completed", error=None)
            if skipped:
                logger.info("Demo job %s completed with %s skipped frame(s)", job_id, skipped)
        else:
            demo_job_store.update(
                job_id,
                status="failed",
                error=_build_zero_frame_error(
                    frames_scored=len(sampled_frames),
                    frames_selected=len(selected),
                    last_parse_error=last_parse_error,
                    best_raw_ocr=best_raw_ocr,
                    best_sharpness=best_sharpness,
                ),
            )
    except Exception as exc:
        logger.exception("Demo video job failed: %s", job_id)
        demo_job_store.update(job_id, status="failed", error=str(exc))
    finally:
        capture.release()


async def run_video_job(
    video_path: Path,
    *,
    job_id: str,
    shipment_number: str | None,
    batch_number: str | None,
    fps: float,
) -> None:
    async with demo_job_store.processing_semaphore:
        await _process_video_file(
            video_path,
            job_id=job_id,
            shipment_number=shipment_number,
            batch_number=batch_number,
            fps=fps,
            source="video",
        )
        if video_path.exists():
            video_path.unlink(missing_ok=True)


async def download_youtube_video(url: str, destination_dir: Path) -> Path:
    destination_dir.mkdir(parents=True, exist_ok=True)
    output_template = str(destination_dir / "%(id)s.%(ext)s")

    def _download() -> None:
        command = [
            "yt-dlp",
            "-f",
            "mp4/best[ext=mp4]/best",
            "--no-playlist",
            "-o",
            output_template,
            url,
        ]
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode != 0:
            detail = (result.stderr or result.stdout or "").strip()
            raise RuntimeError(f"yt-dlp failed (exit {result.returncode}): {detail}")

    await asyncio.to_thread(_download)
    candidates = sorted(destination_dir.glob("*"))
    if not candidates:
        raise ValueError("YouTube download produced no file.")
    return candidates[0]


async def run_youtube_job(
    url: str,
    *,
    job_id: str,
    shipment_number: str | None,
    batch_number: str | None,
    fps: float,
) -> None:
    temp_dir = settings.demo_temp_dir / f"youtube-{job_id}"
    temp_dir.mkdir(parents=True, exist_ok=True)
    try:
        video_path = await download_youtube_video(url, temp_dir)
        async with demo_job_store.processing_semaphore:
            await _process_video_file(
                video_path,
                job_id=job_id,
                shipment_number=shipment_number,
                batch_number=batch_number,
                fps=fps,
                source="youtube",
            )
    except Exception as exc:
        logger.exception("YouTube demo job failed: %s", job_id)
        demo_job_store.update(job_id, status="failed", error=str(exc))
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)
