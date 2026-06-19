# DocStream Loading Dock — Canlı Sunum Script'i

Bu doküman, DocStream Loading Dock PoC için **10-15 dakikalık** canlı demo akışını, konuşmacı notlarını ve yedek planları içerir.

**Hedef kitle:** Yönetim, operasyon ve teknik paydaşlar  
**Mimari özeti:** Edge-AI (OCR) → .NET API (eşleşme doğrulama) → SignalR → Operatör paneli (görsel + sesli alarm)

---

## Hızlı URL'ler

| Servis | URL |
|--------|-----|
| Operatör paneli | http://localhost:5173 |
| .NET API Swagger | http://localhost:5095/swagger |
| Edge-AI Swagger | http://localhost:8000/docs |
| RabbitMQ Management | http://localhost:15672 (guest/guest) |

---

## Sabit demo verisi

Sunum boyunca aynı kodları kullanın; izleyicilerin takip etmesi kolaylaşır.

| Alan | Senaryo A (Match) | Senaryo B (Mismatch) |
|------|-------------------|----------------------|
| Sevkiyat | `SHP-SUNUM-001` | `SHP-SUNUM-001` |
| Ürün | `PAL-ALPHA` | `PAL-WRONG` |
| Batch | `BATCH-01` | `BATCH-01` |
| Miktar | `10` | `10` |

**İrsaliye metni** (`mock_text`):

```
Sevkiyat: SHP-SUNUM-001
PAL-ALPHA BATCH-01 Miktar: 10
```

**Palet metni — Match** (`mock_text`):

```
SHP-SUNUM-001 PAL-ALPHA BATCH-01 QTY: 10
```

**Palet metni — Mismatch** (`mock_text`):

```
SHP-SUNUM-001 PAL-WRONG BATCH-01 QTY: 10
```

> `mock_text` parametresi, OCR motorunun görüntü yerine bu metni kullanmasını sağlar. Sunumda güvenilir ve hızlı sonuç için önerilir. Gerçek OCR gösterimi için `mock_text` olmadan da denenebilir.

---

## Demo Asset Paketi

Sunum dosyalarını otomatik üretin (proje kökünden):

```bash
pip install pillow opencv-python-headless
python scripts/prepare_demo_assets.py
```

| Dosya | Yol | Kullanım |
|-------|-----|----------|
| İrsaliye görüntüsü | `docs/assets/invoice.png` | Senaryo A — `POST /ocr/invoice` |
| Palet etiketi | `docs/assets/pallet-label.png` | Senaryo A/B curl, webcam prop referansı |
| Demo video (10 sn, 1 fps) | `docs/assets/pallet-demo.mp4` | Senaryo D — panelden video yükleme |

> `pallet-demo.mp4` git'e dahil edilmez (`.gitignore`); sunum öncesi script ile yeniden üretin. PNG dosyaları repoda kalır.

---

## Ön hazırlık checklist

Sunumdan **30 dakika önce** tamamlayın.

- [ ] Demo asset'ler hazır:
  ```bash
  python scripts/prepare_demo_assets.py
  ```
  veya `docs/assets/invoice.png`, `pallet-label.png`, `pallet-demo.mp4` mevcut
- [ ] `docker compose up -d --build` — tüm servisler healthy
- [ ] Health kontrolü:
  ```bash
  curl http://localhost:5095/health
  curl http://localhost:8000/health
  ```
- [ ] Operatör paneli açık: http://localhost:5173 — üst çubukta **Bağlandı** görünüyor
- [ ] Ses dosyaları yerinde:
  - `src/DocStream.LoadingDock.Web/public/success.mp3`
  - `src/DocStream.LoadingDock.Web/public/error.mp3`
- [ ] Panelde bir kez tıklayın (tarayıcı ses kilidi); **Sessiz** kapalı olsun
- [ ] Tarayıcı kamera izni verildi (Senaryo C)
- [ ] Demo video hazır: `docs/assets/pallet-demo.mp4` (Senaryo D — video yolu)
- [ ] VEYA YouTube URL'si önceden test edildi (Senaryo D — YouTube yolu; ağ gerekir)
- [ ] Yedek prop: yazdırılmış palet etiketi veya telefonda büyük metin (webcam için)
- [ ] Opsiyonel smoke test:
  ```bash
  pip install httpx pillow
  python scripts/e2e_demo.py --api-url http://localhost:5095 --edge-url http://localhost:8000
  ```
- [ ] Projektör / tam ekran testi (merkez `text-6xl` alarm okunaklı mı?)

---

## Panel UI haritası

```
┌─────────────────────────────────────────────────────────┐
│  DocStream Loading Dock    SignalR: Bağlandı   [Sessiz] │
├─────────────────────────────────────────────────────────┤
│                                                         │
│              YÜKLEME ONAYLANDI / DUR! /                 │
│                  Kapı Bekleniyor                        │
│                                                         │
│         ┌─────────────────────────────────┐             │
│         │     Test Kontrol Paneli         │             │
│         │  Webcam | Video | YouTube       │             │
│         └─────────────────────────────────┘             │
├─────────────────────────────────────────────────────────┤
│ Son Tarama │ Son Demo Job │ Operatör Onayı │ Edge-AI   │
└─────────────────────────────────────────────────────────┘
```

- **Merkez alarm:** yeşil (Match), kırmızı + flash animasyonu (Mismatch), gri (idle)
- **Alarm süresi:** 5 saniye sonra otomatik idle'a döner
- **Test Kontrol Paneli:** webcam (~1 fps), video upload, YouTube linki + job progress bar
- **Footer Son Demo Job:** video/YouTube işlerinin ilerlemesi

---

## Zaman çizelgesi (10-15 dk)

| Dakika | Bölüm | Özet |
|--------|-------|------|
| 0-2 | Giriş + mimari | Problem, çözüm, bileşenler |
| 2-5 | Senaryo A — Match | İrsaliye + doğru palet → yeşil alarm |
| 5-7 | Senaryo B — Mismatch | Yanlış ürün → kırmızı alarm |
| 7-10 | Senaryo C — Webcam | Canlı kamera akışı |
| 10-13 | Senaryo D — Video/YouTube | Async job + progress |
| 13-15 | Kapanış + Q&A | Onay kuyruğu, offline queue, yol haritası |

---

## Bölüm 0: Giriş (0-2 dk)

### Ne yapılır

1. Operatör panelini tam ekran açın (idle — gri **Kapı Bekleniyor**).
2. Mimari diyagramı veya sözlü anlatım.

### Ne söylenir

> "Forklift yükleme kapısından geçerken palet etiketi okunur ve irsaliyedeki beklenen yük ile karşılaştırılır. Eşleşme varsa kapı açılır; yanlış ürün varsa operatör anında uyarılır."

> "Edge-AI'da OCR yapılıyor, .NET API eşleşmeyi doğruluyor, SignalR ile panele gerçek zamanlı alarm gidiyor."

### Beklenen UI

- Üst çubuk: **SignalR: Bağlandı**
- Merkez: **Kapı Bekleniyor**

**Süre:** ~2 dk

---

## Senaryo A: Match — Yeşil alarm (2-5 dk)

### Ne yapılır

1. Panel idle durumda açık kalsın.
2. Edge-AI üzerinden irsaliye yükle (beklenen yük oluştur).
3. Aynı sevkiyat ve ürünle palet tara.
4. Panelde yeşil alarm ve success sesini göster.

### Swagger yolu

1. http://localhost:8000/docs → `POST /ocr/invoice`
2. `file`: `docs/assets/invoice.png`
3. `mock_text`: irsaliye metni (yukarıdaki sabit veri)
4. `POST /ocr/pallet` — `file`: `docs/assets/pallet-label.png`, Match palet `mock_text`, `shipment_number`: `SHP-SUNUM-001`

### curl yolu

Hazır asset dosyalarını kullanın:

```bash
# İrsaliye — beklenen yük
curl -X POST http://localhost:8000/ocr/invoice \
  -F "file=@docs/assets/invoice.png" \
  -F "mock_text=Sevkiyat: SHP-SUNUM-001
PAL-ALPHA BATCH-01 Miktar: 10"

# Palet — Match
curl -X POST http://localhost:8000/ocr/pallet \
  -F "file=@docs/assets/pallet-label.png" \
  -F "mock_text=SHP-SUNUM-001 PAL-ALPHA BATCH-01 QTY: 10" \
  -F "shipment_number=SHP-SUNUM-001"
```

### Ne söylenir

> "İrsaliye OCR ile sisteme yüklendi — bu beklenen yük listesi."
> "Şimdi forklift paleti kapıdan geçiriyor… sistem eşleşmeyi doğruladı."

> "Operatör yeşil ekran ve onay sesi alıyor — yükleme güvenli şekilde devam edebilir."

### Beklenen UI

| Öğe | Değer |
|-----|-------|
| Merkez başlık | **Yükleme Onaylandı** |
| Arka plan | Yeşil |
| Ses | `success.mp3` |
| Son Tarama widget | `Match`, `SHP-SUNUM-001`, `PAL-ALPHA` |
| ~5 sn sonra | Otomatik idle'a döner |

**Süre:** ~3 dk

---

## Senaryo B: Mismatch — Kırmızı alarm (5-7 dk)

### Ne yapılır

1. Senaryo A'daki irsaliye verisi hâlâ sistemde (aynı sevkiyat).
2. Yanlış ürün kodlu palet gönder.
3. Kırmızı alarm ve error sesini göster.

### curl yolu

```bash
curl -X POST http://localhost:8000/ocr/pallet \
  -F "file=@docs/assets/pallet-label.png" \
  -F "mock_text=SHP-SUNUM-001 PAL-WRONG BATCH-01 QTY: 10" \
  -F "shipment_number=SHP-SUNUM-001"
```

### Ne söylenir

> "Bu sefer forklift yanlış ürünü taşıyor — sistem anında müdahale ediyor."

> "Operatör DUR uyarısı alıyor. Kapı açılmaz; operasyon durdurulur."

### Beklenen UI

| Öğe | Değer |
|-----|-------|
| Merkez başlık | **DUR!** |
| Arka plan | Kırmızı + flash animasyonu |
| Ses | `error.mp3` |
| Son Tarama widget | `Mismatch` |
| ~5 sn sonra | Otomatik idle |

**Süre:** ~2 dk

---

## Senaryo C: Webcam canlı tarama (7-10 dk)

### Ne yapılır

1. Senaryo A irsaliyesi yüklü olsun (Match için).
2. Panel → **Test Kontrol Paneli** → **Webcam Başlat** sekmesi.
3. **Sevkiyat no** alanına `SHP-SUNUM-001` yazın (OCR yanlış okursa override sağlar; ürün/batch/miktar yine görüntüden gelmeli).
4. **Webcam Başlat** butonuna tıklayın; tarayıcı kamera izni verin.
5. Kameraya `docs/assets/pallet-label.png` yazdırılmış kopya veya telefonda büyük metin gösterin:
   `SHP-SUNUM-001 PAL-ALPHA BATCH-01 QTY: 10`
6. Her ~1 saniyede bir kare Edge-AI'ye gider (`source=webcam`, `shipment_number` form alanı dahil).

### Ne söylenir

> "Üretim ortamında sabit RTSP kameralar kullanılır; sunumda tarayıcı kamerası ile aynı pipeline'ı canlı gösteriyoruz."

> "Edge-AI container'ı host kamerasına bağlanmaz — kareler tarayıcıdan JPEG olarak gelir."

> "Her saniye bir kare işleniyor; eşleşme olursa yine yeşil alarm tetiklenir."

### Beklenen UI

- Webcam önizleme panelde görünür
- "Son frame: HH:MM:SS" güncellenir
- Match durumunda yeşil alarm (OCR metni doğru okunursa)

### Önemli notlar

- Docker Edge-AI **host webcam'ine erişemez** — yalnızca tarayıcı `getUserMedia`
- İlk tıklama ses kilidini de açar
- Webcam başarısız olursa → Senaryo D'ye geçin (yedek plan)

**Süre:** ~3 dk

---

## Senaryo D: Video veya YouTube (10-13 dk)

### Video yolu (önerilen)

1. Hazır demo videosu: `docs/assets/pallet-demo.mp4` (10 sn, palet etiketi metni görünür).
2. **Önce İrsaliye Yönetimi**'nden `SHP-SUNUM-001` beklenen yükü ekleyin.
3. Panel → **Video Yükle** sekmesi → `docs/assets/pallet-demo.mp4` dosyasını seçin.
4. **Sevkiyat no alanına `SHP-SUNUM-001` yazın** — OCR sevkiyatı okuyamazsa form değeri kullanılır.
5. Progress bar ve footer **Son Demo Job** widget'ını izleyin.

### YouTube yolu (alternatif)

1. Panel → **YouTube Linki** sekmesi.
2. Önceden test edilmiş kısa URL girin → **YouTube OCR Başlat**.
3. Container'da `ffmpeg` + `yt-dlp` gerekir; ağ bağlantısı şart.

### Ne söylenir

> "Kayıtlı forklift kamerası görüntüsü veya demo videosu ile batch işleme yapıyoruz."

> "Uzun videolar HTTP'yi bloke etmez — async job kuyruğu, ilerleme çubuğu ve sonuç özeti panelde görünür."

### Beklenen UI

| Öğe | Değer |
|-----|-------|
| Test Kontrol Paneli | Progress bar, `running` → `completed` |
| Son Demo Job widget | Frame sayısı, yüzde ilerleme |
| Her işlenen kare | OCR pipeline → olası Match/Mismatch alarmları |

### Sunum ipucu

Video upload yolu daha öngörülebilir. YouTube canlı sunumda ağ gecikmesi riski taşır — provada mutlaka test edin.

**Süre:** ~3 dk

---

## Kapanış ve Q&A (13-15 dk)

### Ne söylenir

> "Düşük OCR güven skorunda tarama otomatik API'ye gitmez — footer'daki Operatör Onayı kuyruğuna düşer."

> "API kapalıyken Edge-AI offline kuyruğa yazar; API açılınca otomatik iletilir."

> "Ham görüntü RabbitMQ'ya gitmez — yalnızca metadata ve doğrulama sonuçları akar."

### Bonus gösterim (zaman kalırsa)

- Footer **Operatör Onayı** → Onayla / Reddet
- Edge-AI **Kamera / Edge-AI** widget: OCR süresi, kuyruk derinliği
- RabbitMQ Management UI (http://localhost:15672)

**Süre:** ~2 dk

---

## Yedek plan (fallback)

| Sorun | Belirti | Yedek aksiyon |
|-------|---------|---------------|
| Edge-AI çöktü | `curl http://localhost:8000/health` başarısız; Kamera widget hata | `docker compose restart edge-ai`. Geçici: .NET Swagger `POST /api/scanned-loads` ile SignalR tetikle (OCR atlanır) |
| API çöktü | Panel "Bağlantı hatası" | `docker compose restart api`. Edge-AI `forwardStatus: queued` — offline queue anlat |
| SignalR kopuk | "Bağlantı kesildi" / "Yeniden bağlanıyor" | Sayfayı yenile; API health kontrol |
| Webcam reddedildi | Panelde kırmızı webcam hatası | Senaryo D (video upload) |
| Ses çalmıyor | Alarm görünür, ses yok | Panele tıkla; **Sessiz** kapalı; `public/success.mp3` ve `error.mp3` dosyalarını kontrol et |
| OCR güven düşük | Review kuyruğu doluyor | Footer **Onayla** — operatör onay akışını göster |
| Her şey çöktü | — | Arka planda `python scripts/e2e_demo.py` çalıştır; paneli canlı izlet |

### API üzerinden doğrudan SignalR tetikleme (OCR bypass)

Match:
```bash
curl -X POST http://localhost:5095/api/scanned-loads \
  -H "Content-Type: application/json" \
  -d '{
    "shipmentNumber": "SHP-SUNUM-001",
    "productCode": "PAL-ALPHA",
    "batchNumber": "BATCH-01",
    "quantity": 10,
    "cameraId": "CAM-FALLBACK",
    "rawOcrText": "PAL-ALPHA BATCH-01 QTY:10"
  }'
```

Mismatch için `productCode`: `PAL-WRONG` kullanın (önce irsaliye yüklenmiş olmalı).

### Sorun giderme komutları

```bash
docker compose ps
docker compose logs edge-ai --tail 50
docker compose logs api --tail 50
docker compose restart edge-ai api frontend
```

---

## Ekler

### Panel widget sözlüğü

| Widget | Kaynak | Açıklama |
|--------|--------|----------|
| Son Tarama | `GET /api/scanned-loads/latest` | Son match/mismatch özeti |
| Son Demo Job | `GET /demo/jobs` | Video/YouTube async iş durumu |
| Operatör Onayı | `GET /review-queue` | Düşük güven OCR bekleyenler |
| Kamera / Edge-AI | `GET /metrics` | RTSP, OCR süresi, kuyruk |

### Endpoint tablosu

| Method | Endpoint | Kullanım |
|--------|----------|----------|
| POST | `/ocr/invoice` | İrsaliye OCR → beklenen yük |
| POST | `/ocr/pallet` | Palet OCR (webcam, HTTP, video kareleri) |
| POST | `/demo/video` | Video upload → async job |
| POST | `/demo/youtube` | YouTube URL → async job |
| GET | `/demo/jobs/{id}` | Job durumu + ilerleme |
| GET | `/demo/jobs` | Son job listesi |
| POST | `/api/expected-loads` | Manuel beklenen yük (Swagger) |
| POST | `/api/scanned-loads` | Manuel tarama / fallback |
| GET | `/health` | API ve Edge-AI sağlık |

### SignalR event'leri

| Event | Anlam |
|-------|-------|
| `LoadMatchApproved` | Yeşil alarm |
| `LoadMismatchAlert` | Kırmızı alarm |

---

## Provada kontrol listesi (5 dk)

1. [ ] `docs/assets/` dosyaları mevcut (`invoice.png`, `pallet-label.png`, `pallet-demo.mp4`)
2. [ ] Senaryo A — yeşil alarm + ses
3. [ ] Senaryo B — kırmızı alarm + ses
4. [ ] Senaryo C — webcam kare akışı (veya yedek: video)
5. [ ] Senaryo D — video progress tamamlanıyor
6. [ ] 5 sn sonra idle dönüşü çalışıyor
7. [ ] Yedek plan curl komutları kopyalanabilir durumda

---

*Son güncelleme: Görev 9 — Demo asset paketi + canlı sunum script'i*
