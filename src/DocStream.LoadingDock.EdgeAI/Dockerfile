FROM python:3.12-slim

WORKDIR /app

ARG INSTALL_EASYOCR=false

RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    tesseract-ocr-tur \
    tesseract-ocr-eng \
    libgl1 \
    libglib2.0-0 \
    libzbar0 \
    ffmpeg \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY requirements-easyocr.txt .
RUN if [ "$INSTALL_EASYOCR" = "true" ]; then pip install --no-cache-dir -r requirements-easyocr.txt; fi

COPY app ./app
COPY data ./data

ENV QUEUE_DIR=/app/data/queue
ENV CAMERA_WATCH_DIR=/app/data/camera_inbox
ENV DEMO_TEMP_DIR=/app/data/demo_temp
ENV API_BASE_URL=http://host.docker.internal:5095
ENV OCR_ENGINE=tesseract
ENV OCR_ENGINE_VIDEO=easyocr
ENV CAMERA_WATCH_ENABLED=true

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
