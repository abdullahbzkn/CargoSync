from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    api_base_url: str = "http://localhost:5095"
    queue_dir: Path = Path("./data/queue")
    review_queue_dir: Path = Path("./data/review_queue")
    ocr_engine: str = "stub"
    ocr_engine_video: str = "easyocr"
    ocr_min_confidence: float = 0.75
    tesseract_lang: str = "tur+eng"
    easyocr_langs: str = "tr,en"
    queue_flush_interval_seconds: int = 30
    api_timeout_seconds: float = 5.0
    max_queue_retries: int = 5
    default_camera_id: str = "CAM-DOCK-01"
    camera_watch_enabled: bool = False
    camera_watch_dir: Path = Path("./data/camera_inbox")
    camera_watch_interval_seconds: int = 5
    rtsp_url: str = ""
    rtsp_capture_interval_seconds: int = 30
    rtsp_shipment_number: str = ""
    rtsp_frame_skip: int = 5
    rtsp_reconnect_max_seconds: int = 30
    rtsp_queue_maxsize: int = 2
    demo_temp_dir: Path = Path("./data/demo_temp")
    demo_max_video_duration_seconds: int = 120
    demo_video_fps: float = 3.0
    demo_video_top_frames: int = 8
    demo_max_concurrent_jobs: int = 1


settings = Settings()
