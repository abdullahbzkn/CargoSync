# DocStream Loading Dock — Test Rehberi

Bu doküman, test öncesi sistemin ne okuduğunu, hangi alanların zorunlu olduğunu ve tüm eşleşme senaryolarını açıklar.

**İlgili dosyalar:**
- OCR parser: `src/DocStream.LoadingDock.EdgeAI/app/services/parsers.py`
- Eşleşme: `src/DocStream.LoadingDock.Application/Services/LoadVerificationService.cs`
- Canlı sunum: `docs/DEMO_SCRIPT.md`

---

## Mimari (iki aşama)

1. **Edge-AI (OCR + parse):** Görüntüden metin çıkarır, regex ile alanları ayrıştırır.
2. **.NET API (eşleşme):** Okunan veriyi beklenen irsaliye (`Pending`) ile karşılaştırır.

Sabit bir görsel şablonu **yoktur**. Metin içinde desen aranır; layout/konum önemli değildir.

---

## Palet / kapı taraması — zorunlu alanlar

| Alan | Zorunlu | Tanınan desen | Örnek |
|------|---------|---------------|-------|
| Sevkiyat | Evet* | `SHP-...` veya `Sevkiyat: ...` | `SHP-SUNUM-001` |
| Ürün | Evet | `PAL-...` veya `Ürün: ...` | `PAL-ALPHA` |
| Batch | Evet | `BATCH-...` veya `Lot: ...` | `BATCH-01` |
| Miktar | Evet | `Miktar: N` veya `QTY: N` | `QTY: 10` |

\* `POST /ocr/pallet` isteğinde `shipment_number` form alanı doluysa OCR'da sevkiyat bulunmasa bile parse geçer (webcam, video, YouTube).

**Örnek palet metni (tek veya çok satır):**

```
SHP-SUNUM-001
PAL-ALPHA
BATCH-01
QTY: 10
```

Parse hatası → HTTP **422** (`Could not parse fields: ...`). API eşleşmesine girmez.

---

## İrsaliye OCR — kurallar

| Alan | Kural |
|------|-------|
| Sevkiyat | Üst satırda bir kez; alt satırlara yayılır |
| Ürün + Batch + Miktar | Her satırda zorunlu |
| En az 1 geçerli satır | Zorunlu |

**Örnek:**

```
Sevkiyat: SHP-SUNUM-001
PAL-ALPHA BATCH-01 Miktar: 10
```

`POST /ocr/invoice` → doğrudan beklenen yük oluşturur.

---

## İrsaliye Yönetimi formu

| Alan | UI zorunlu | Eşleşmede |
|------|------------|-----------|
| Sevkiyat No | Evet | Tam string eşleşmesi (case-sensitive) |
| Ürün Kodu | Evet | Büyük/küçük harf duyarsız |
| Batch | Evet | Beklenen doluysa okunan da dolu ve eşit olmalı |
| Miktar | Evet (>0) | Okunan miktar zorunlu ve tam eşit olmalı |

---

## Eşleşme senaryoları (test matrisi)

| # | Durum | Beklenen sonuç | Tipik mesaj |
|---|--------|----------------|-------------|
| 1 | Sevkiyat pending'de yok | Mismatch | Bu sevkiyat için bekleyen yük bulunamadı |
| 2 | Ürün farklı | Mismatch | İrsaliyede bu ürün yok |
| 3 | Batch farklı | Mismatch | Parti numarası uyuşmuyor |
| 4 | Miktar az (50 vs 150) | Mismatch | Miktar uyuşmuyor |
| 5 | Miktar fazla (200 vs 150) | Mismatch | Miktar uyuşmuyor |
| 6 | Tüm alanlar aynı | Match | Yükleme onaylandı |
| 7 | Okunan miktar yok | Mismatch | Miktar okunamadı |
| 8 | Beklenen batch dolu, okunan boş | Mismatch | Parti numarası okunamadı |
| 9 | Match sonrası aynı pending tekrar | Mismatch | Pending artık Matched |
| 10 | Aynı sevkiyatta 2 ürün pending | Ürüne göre aday seçilir | — |
| 11 | OCR parse eksik alan | HTTP 422 | API'ye gitmez |
| 12 | OCR güveni < 0.75 | review kuyruğu | Canlı alarm yok |

**Parçalı yükleme desteklenmez.** Miktar farkı (az veya fazla) tek taramada doğrudan red edilir. Kümülatif sayaç yoktur.

---

## Demo veri seti

| Senaryo | Sevkiyat | Ürün | Batch | Miktar |
|---------|----------|------|-------|--------|
| Match (A) | `SHP-SUNUM-001` | `PAL-ALPHA` | `BATCH-01` | `10` |
| Mismatch (B) | `SHP-SUNUM-001` | `PAL-WRONG` | `BATCH-01` | `10` |

Asset'ler: `python scripts/prepare_demo_assets.py` → `docs/assets/`

---

## Manuel test adımları

### Ön hazırlık

```bash
docker compose up -d --build
curl http://localhost:5095/health
curl http://localhost:8000/health
```

Panel: http://localhost:5173

### Senaryo 6 — Match

1. **İrsaliye Yönetimi** → beklenen yük: `SHP-SUNUM-001`, `PAL-ALPHA`, `BATCH-01`, `10`
2. Edge-AI Swagger veya curl ile palet:

```bash
curl -X POST http://localhost:8000/ocr/pallet \
  -F "file=@docs/assets/pallet-label.png" \
  -F "mock_text=SHP-SUNUM-001 PAL-ALPHA BATCH-01 QTY: 10"
```

3. Panelde yeşil alarm; **İşlem Geçmişi**'nde Match ve detaylı mesaj.

### Senaryo 2 — Ürün Mismatch

Beklenen yük aynı; palet `mock_text`:

```
SHP-SUNUM-001 PAL-WRONG BATCH-01 QTY: 10
```

### Senaryo 1 — Sevkiyat bulunamadı

Beklenen: `SHP-SUNUM-001`; palet: `SHP-FARKLI-999 PAL-ALPHA BATCH-01 QTY: 10`

### Senaryo 4 — Miktar az

Beklenen miktar `150`; palet `QTY: 50` → Mismatch.

### Webcam testi

1. **Canlı Tarama** sayfası
2. Sevkiyat no ve batch no: pending ile aynı değer (override)
3. Webcam Başlat; telefonda palet metnini göster
4. Son frame zamanı güncellenmeli

### Gerçek video testi (depo etiketi / ekran kaydı)

1. **İrsaliye Yönetimi**'nde beklenen yük kaydı:
   - Sevkiyat: `SHP-DEMO-D4567E90`
   - Ürün: `PAL-11322-JJ`
   - Batch: `BATCH-ALT`
   - Miktar: `150`
2. Panel → Video Yükle:
   - Sevkiyat override: `SHP-DEMO-D4567E90`
   - Batch override: `BATCH-ALT` (etikette batch yoksa zorunlu)
   - FPS: `3` (varsayılan; en net 8 kare seçilir)
3. Videoda **etiket bölgesi kadrajda** olsun; tam ekran YouTube UI yerine crop'lu kayıt tercih edin.
4. Job tamamlanınca footer'da metadata: taranan kare sayısı, seçilen net kare, en iyi OCR örneği.

Edge-AI video pipeline: netlik skoru → ROI crop → çoklu ön işleme → EasyOCR + barkod → label parser.

```bash
curl -X POST http://localhost:8000/demo/video \
  -F "file=@pallet-recording.mp4" \
  -F "shipment_number=SHP-DEMO-D4567E90" \
  -F "batch_number=BATCH-ALT" \
  -F "fps=3"
```

### Otomatik smoke

```bash
pip install httpx pillow
python scripts/e2e_demo.py --api-url http://localhost:5095 --edge-url http://localhost:8000
```

### Birim testler

```bash
# .NET
dotnet test src/DocStream.LoadingDock.Application.Tests

# Python (EdgeAI dizininde)
cd src/DocStream.LoadingDock.EdgeAI
pip install -r requirements.txt
pytest
```

---

## Sık hatalar

| Belirti | Olası neden |
|---------|-------------|
| Mismatch ama ürün aynı görünüyor | Sevkiyat no karakter farkı (`SHP-DEMO-D4567E90` vs `...H7E90`) |
| 422 parse hatası | Görüntüde ürün/miktar okunamadı; batch override eksik olabilir |
| Video job 0 kare | Etiket küçük/blur; sevkiyat+batch override girin; FPS 3; etiketi kadraja alın |
| Alarm yok, review doluyor | OCR güveni düşük; Operatör Onayı widget'ından inceleyin |
| Webcam çalışmıyor | Docker host kamerasına erişemez; tarayıcı izni gerekir |

---

## API uç noktaları (test)

| Metot | URL | Açıklama |
|-------|-----|----------|
| POST | `http://localhost:8000/ocr/invoice` | İrsaliye → beklenen yük |
| POST | `http://localhost:8000/ocr/pallet` | Palet → tarama + eşleşme |
| POST | `http://localhost:5095/api/expected-loads` | Manuel beklenen yük |
| GET | `http://localhost:5095/api/scanned-loads` | İşlem geçmişi |
| GET | `http://localhost:5095/api/scanned-loads/latest` | Son tarama |
