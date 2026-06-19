import asyncio
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.config import settings
from app.models.schemas import DemoJobAcceptedResponse, DemoJobResponse
from app.services.demo_job_store import demo_job_store
from app.services.video_processor import run_video_job, run_youtube_job

router = APIRouter(prefix="/demo", tags=["demo"])

SUPPORTED_VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm"}


def _to_job_response(job) -> DemoJobResponse:
    progress = 0.0
    if job.total_frames > 0:
        progress = min(job.frames_processed / job.total_frames, 1.0)
    return DemoJobResponse(
        jobId=job.id,
        type=job.type,
        status=job.status,
        createdAt=job.created_at,
        framesProcessed=job.frames_processed,
        totalFrames=job.total_frames,
        progress=round(progress, 3),
        results=job.results,
        error=job.error,
    )


@router.post("/video", response_model=DemoJobAcceptedResponse, status_code=202)
async def upload_demo_video(
    file: UploadFile = File(...),
    shipment_number: str | None = Form(default=None),
    batch_number: str | None = Form(default=None),
    fps: float = Form(default=3.0),
) -> DemoJobAcceptedResponse:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Video file is required.")

    suffix = Path(file.filename).suffix.lower()
    if suffix not in SUPPORTED_VIDEO_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Unsupported video format.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Video file is empty.")

    job = demo_job_store.create("video")
    settings.demo_temp_dir.mkdir(parents=True, exist_ok=True)
    video_path = settings.demo_temp_dir / f"{job.id}{suffix}"
    video_path.write_bytes(content)

    asyncio.create_task(
        run_video_job(
            video_path,
            job_id=job.id,
            shipment_number=shipment_number,
            batch_number=batch_number,
            fps=fps or settings.demo_video_fps,
        )
    )
    return DemoJobAcceptedResponse(jobId=job.id, status="pending")


@router.post("/youtube", response_model=DemoJobAcceptedResponse, status_code=202)
async def process_youtube_video(
    url: str = Form(...),
    shipment_number: str | None = Form(default=None),
    batch_number: str | None = Form(default=None),
    fps: float = Form(default=3.0),
) -> DemoJobAcceptedResponse:
    if not url.strip():
        raise HTTPException(status_code=400, detail="YouTube URL is required.")

    job = demo_job_store.create("youtube")
    asyncio.create_task(
        run_youtube_job(
            url.strip(),
            job_id=job.id,
            shipment_number=shipment_number,
            batch_number=batch_number,
            fps=fps or settings.demo_video_fps,
        )
    )
    return DemoJobAcceptedResponse(jobId=job.id, status="pending")


@router.get("/jobs/{job_id}", response_model=DemoJobResponse)
async def get_demo_job(job_id: str) -> DemoJobResponse:
    job = demo_job_store.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Demo job not found.")
    return _to_job_response(job)


@router.get("/jobs", response_model=list[DemoJobResponse])
async def list_demo_jobs() -> list[DemoJobResponse]:
    return [_to_job_response(job) for job in demo_job_store.list_recent()]
