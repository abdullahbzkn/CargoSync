# CargoSync

Yükleme kapısında palet etiketini okuyup irsaliye ile karşılaştıran **Edge-AI destekli doğrulama sistemi**. Forklift geçerken etiket OCR/barkod ile taranır; ürün, batch ve miktar beklenen yük ile eşleşirse onay, uyuşmazlıkta anlık alarm verilir.

> PoC / demo amaçlıdır. Üretim ortamında RTSP kameralar, sabit kapı sensörleri ve ERP entegrasyonu ile genişletilebilir.

## Ne yapar?

1. **İrsaliye kaydı** — Beklenen sevkiyat, ürün, batch ve miktar sisteme girilir.
2. **Kapı taraması** — Kamera / video / webcam ile etiket okunur.
3. **Doğrulama** — .NET API okunan veriyi pending irsaliye ile karşılaştırır.
4. **Alarm** — SignalR ile operatör paneline yeşil (Match) veya kırmızı (Mismatch) bildirim gider.

## Mimari

```
Palet görüntüsü → Edge-AI (OCR + barkod + parser) → .NET API (eşleşme) → SignalR → Operatör paneli
                              ↓
                        PostgreSQL · RabbitMQ
```

| Bileşen | Teknoloji | Port |
|---------|-----------|------|
| Operatör paneli | React, Vite, Tailwind, SignalR | 5173 |
| API | .NET 9, EF Core, SignalR | 5095 |
| Edge-AI | Python, FastAPI, Tesseract / EasyOCR, pyzbar | 8000 |
| Veritabanı | PostgreSQL | 5433 |
| Mesaj kuyruğu | RabbitMQ | 5672 / 15672 |

## Hızlı başlangıç

**Gereksinimler:** Docker Desktop (önerilen), veya .NET 9 + Node 22 + Python 3.12

```bash
git clone https://github.com/abdullahbzkn/CargoSync.git
cd CargoSync
docker compose up -d --build
```

| Servis | URL |
|--------|-----|
| Operatör paneli | http://localhost:5173 |
| API Swagger | http://localhost:5095/swagger |
| Edge-AI Swagger | http://localhost:8000/docs |
| RabbitMQ UI | http://localhost:15672 (guest/guest) |

### Tipik demo akışı

1. **İrsaliye Yönetimi** (`/expected-loads`) — beklenen yükü girin.
2. **Canlı Tarama** (`/live`) — webcam, video veya YouTube ile etiket okutun.
3. Panelde **yeşil onay** veya **kırmızı alarm** görün; geçmiş `/history` sayfasında detaylı mesajlar listelenir.

Demo verisi: `SHP-SUNUM-001` · `PAL-ALPHA` · `BATCH-01` · `10`  
Asset üretimi: `python scripts/prepare_demo_assets.py`

## Edge-AI özellikleri

- **Çoklu kaynak:** HTTP, webcam, video, YouTube, RTSP, klasör izleyici
- **Video pipeline:** Netlik skoruna göre en iyi kareler, ROI crop, çoklu ön işleme
- **Label parser:** Gerçek depo etiketleri (`11322-JJ`, `150`) + demo formatı (`PAL-`, `BATCH-`, `QTY:`)
- **Barkod:** pyzbar ile Code128 / EAN desteği
- **Motorlar:** `OCR_ENGINE=tesseract` (genel), `OCR_ENGINE_VIDEO=easyocr` (video kareleri)

Video testinde panelden **sevkiyat** ve **batch override** girin; etiket kadrajda olsun.

## Proje yapısı

```
src/
├── DocStream.LoadingDock.Api/            # REST + SignalR
├── DocStream.LoadingDock.Application/    # Eşleşme mantığı
├── DocStream.LoadingDock.Core/           # Domain modelleri
├── DocStream.LoadingDock.Infrastructure/ # PostgreSQL, RabbitMQ
├── DocStream.LoadingDock.Web/            # React operatör paneli
├── DocStream.LoadingDock.EdgeAI/         # FastAPI OCR servisi
└── DocStream.LoadingDock.Application.Tests/
docs/          # DEMO_SCRIPT.md, TESTING_GUIDE.md
scripts/       # e2e_demo.py, prepare_demo_assets.py
```

## Test

```bash
# Smoke (servisler ayaktayken)
python scripts/e2e_demo.py --api-url http://localhost:5095 --edge-url http://localhost:8000

# Birim testler
dotnet test src/DocStream.LoadingDock.Application.Tests
cd src/DocStream.LoadingDock.EdgeAI && pip install -r requirements.txt && pytest
```

Detaylı senaryolar: [docs/TESTING_GUIDE.md](docs/TESTING_GUIDE.md)  
Canlı sunum scripti: [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md)

## Ortam değişkenleri (Edge-AI)

| Değişken | Varsayılan | Açıklama |
|----------|------------|----------|
| `OCR_ENGINE` | tesseract | stub · tesseract · easyocr |
| `OCR_ENGINE_VIDEO` | easyocr | Video/YouTube kareleri |
| `OCR_MIN_CONFIDENCE` | 0.75 | Altında review kuyruğu |
| `DEMO_VIDEO_FPS` | 3 | Video örnekleme hızı |
| `DEMO_VIDEO_TOP_FRAMES` | 8 | En net kare sayısı |

## Lisans

Bu depo demo / PoC kapsamındadır. Ticari kullanım için ayrı değerlendirme gerekir.
