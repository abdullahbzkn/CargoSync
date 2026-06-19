import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import demo, health, metrics, ocr, review
from app.services.folder_watcher import folder_watch_worker
from app.services.queue_worker import queue_flush_worker
from app.services.rtsp_stream import rtsp_stream_worker

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    stop_event = asyncio.Event()
    worker_task = asyncio.create_task(queue_flush_worker(stop_event))
    folder_task = asyncio.create_task(folder_watch_worker(stop_event))
    rtsp_task = asyncio.create_task(rtsp_stream_worker(stop_event))
    logger.info("Edge-AI OCR service started")
    yield
    stop_event.set()
    await asyncio.gather(worker_task, folder_task, rtsp_task, return_exceptions=True)
    logger.info("Edge-AI OCR service stopped")


app = FastAPI(
    title="DocStream Loading Dock Edge-AI",
    description="OCR service for invoice and pallet label processing",
    version="0.4.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(metrics.router)
app.include_router(ocr.router)
app.include_router(review.router)
app.include_router(demo.router)
