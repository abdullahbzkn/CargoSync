# DocStream Loading Dock Edge-AI

FastAPI OCR servisi — irsaliye ve palet etiketi görüntülerini okuyup .NET API'ye iletir.

## Endpoint'ler

| Method | Path | Açıklama |
|--------|------|----------|
| GET | `/health` | Servis + API erişilebilirlik + kuyruk derinliği |
| GET | `/metrics` | OCR süresi, RTSP durumu, kuyruk metrikleri |
| GET | `/review-queue` | Düşük güven skorlu bekleyen taramalar |
| POST | `/review-queue/{id}/approve` | Operatör onayı → API'ye ilet |
| POST | `/review-queue/{id}/reject` | Reddet |
| POST | `/ocr/invoice` | Çok satırlı irsaliye OCR |
| POST | `/ocr/pallet` | Palet etiketi OCR (webcam kareleri dahil) |
| POST | `/demo/video` | Video upload → async OCR job (`202` + `jobId`) |
| POST | `/demo/youtube` | YouTube URL → indir + async OCR job |
| GET | `/demo/jobs/{id}` | Job durumu, ilerleme, özet sonuçlar |
| GET | `/demo/jobs` | Son demo job listesi |

## Sunum modu

1. `docker compose up -d --build`
2. Operatör paneli: http://localhost:5173
3. **Webcam:** yalnızca tarayıcı `getUserMedia` — Python tarafında `cv2.VideoCapture(0)` yok
4. **Video / YouTube:** async job kuyruğu; `DEMO_TEMP_DIR` (`./data/demo_temp` volume)
5. **YouTube:** Docker imajında `ffmpeg` + `yt-dlp` kurulu olmalı
6. Ses dosyaları: frontend `public/success.mp3`, `public/error.mp3` (placeholder → sunumda değiştirin)

## OCR güven eşiği

`OCR_MIN_CONFIDENCE` (varsayılan `0.75`) altındaki taramalar otomatik API'ye gitmez; `data/review_queue/` altına yazılır.

## RTSP sürekli stream

`RTSP_URL` doluysa `rtsp_stream.py` sürekli okur:
- Frame skip (`RTSP_FRAME_SKIP`)
- Reconnect + exponential backoff
- Backpressure (pipeline meşgulken kare atlanır)

## Docker

```bash
docker compose up -d edge-ai api
```

Bkz. kök `README.md` ve `.env.example`
