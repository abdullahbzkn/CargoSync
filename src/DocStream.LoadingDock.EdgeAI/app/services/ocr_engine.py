from io import BytesIO
import logging
from typing import Literal, Protocol

import pytesseract
from PIL import Image, UnidentifiedImageError

from app.config import settings
from app.models.ocr_result import OcrResult
from app.services.image_preprocessor import PreprocessProfile, preprocess_for_ocr, preprocess_variants

DEFAULT_STUB_TEXT = "SHP-001 PAL-001 BATCH-01 Miktar:10"

logger = logging.getLogger(__name__)


class OcrEngine(Protocol):
    def extract(
        self,
        image_bytes: bytes,
        *,
        mock_text: str | None = None,
        filename: str | None = None,
        upscale: bool = False,
        profile: PreprocessProfile = "default",
    ) -> OcrResult:
        ...

    def extract_best(
        self,
        image_bytes: bytes,
        *,
        mock_text: str | None = None,
        filename: str | None = None,
        upscale: bool = False,
        profile: PreprocessProfile = "default",
    ) -> OcrResult:
        ...


def _pick_best_result(results: list[OcrResult]) -> OcrResult:
    if not results:
        return OcrResult(text="", confidence=0.0)

    def score(result: OcrResult) -> tuple[int, float, int]:
        text = result.text.strip()
        return (1 if text else 0, result.confidence, len(text))

    return max(results, key=score)


def _tesseract_from_image(image: Image.Image) -> OcrResult:
    data = pytesseract.image_to_data(image, lang=settings.tesseract_lang, output_type=pytesseract.Output.DICT)
    confidences = [
        float(conf) / 100.0
        for conf, text in zip(data["conf"], data["text"], strict=False)
        if text and str(conf) != "-1"
    ]
    text = pytesseract.image_to_string(image, lang=settings.tesseract_lang).strip()
    confidence = sum(confidences) / len(confidences) if confidences else 0.5
    return OcrResult(text=text, confidence=confidence)


class StubOcrEngine:
    def extract(
        self,
        image_bytes: bytes,
        *,
        mock_text: str | None = None,
        filename: str | None = None,
        upscale: bool = False,
        profile: PreprocessProfile = "default",
    ) -> OcrResult:
        try:
            with Image.open(BytesIO(image_bytes)) as image:
                image.verify()
        except UnidentifiedImageError as exc:
            raise ValueError("Uploaded file is not a valid image.") from exc

        if mock_text and mock_text.strip():
            return OcrResult(text=mock_text.strip(), confidence=1.0)

        if filename and filename.strip():
            stem = filename.rsplit(".", 1)[0]
            if stem.strip():
                return OcrResult(text=stem.replace("_", " ").replace("-", " "), confidence=0.95)

        return OcrResult(text=DEFAULT_STUB_TEXT, confidence=0.95)

    def extract_best(
        self,
        image_bytes: bytes,
        *,
        mock_text: str | None = None,
        filename: str | None = None,
        upscale: bool = False,
        profile: PreprocessProfile = "default",
    ) -> OcrResult:
        return self.extract(
            image_bytes,
            mock_text=mock_text,
            filename=filename,
            upscale=upscale,
            profile=profile,
        )


class TesseractOcrEngine:
    def extract(
        self,
        image_bytes: bytes,
        *,
        mock_text: str | None = None,
        filename: str | None = None,
        upscale: bool = False,
        profile: PreprocessProfile = "default",
    ) -> OcrResult:
        if mock_text and mock_text.strip():
            return OcrResult(text=mock_text.strip(), confidence=1.0)

        image = preprocess_for_ocr(image_bytes, upscale=upscale, profile=profile)
        return _tesseract_from_image(image)

    def extract_best(
        self,
        image_bytes: bytes,
        *,
        mock_text: str | None = None,
        filename: str | None = None,
        upscale: bool = False,
        profile: PreprocessProfile = "default",
    ) -> OcrResult:
        if mock_text and mock_text.strip():
            return OcrResult(text=mock_text.strip(), confidence=1.0)

        results = [
            _tesseract_from_image(image)
            for _, image in preprocess_variants(image_bytes, upscale=upscale, profile=profile)
        ]
        return _pick_best_result(results)


class EasyOcrEngine:
    def __init__(self) -> None:
        import easyocr

        langs = [lang.strip() for lang in settings.easyocr_langs.split(",") if lang.strip()]
        self._reader = easyocr.Reader(langs, gpu=False)

    def _read_image(self, image: Image.Image) -> OcrResult:
        import numpy as np

        results = self._reader.readtext(np.array(image))
        if not results:
            return OcrResult(text="", confidence=0.0)
        lines = [text for _, text, _ in results]
        confidences = [float(conf) for _, _, conf in results]
        return OcrResult(
            text="\n".join(lines).strip(),
            confidence=sum(confidences) / len(confidences),
        )

    def extract(
        self,
        image_bytes: bytes,
        *,
        mock_text: str | None = None,
        filename: str | None = None,
        upscale: bool = False,
        profile: PreprocessProfile = "default",
    ) -> OcrResult:
        if mock_text and mock_text.strip():
            return OcrResult(text=mock_text.strip(), confidence=1.0)

        image = preprocess_for_ocr(image_bytes, upscale=upscale, profile=profile)
        return self._read_image(image)

    def extract_best(
        self,
        image_bytes: bytes,
        *,
        mock_text: str | None = None,
        filename: str | None = None,
        upscale: bool = False,
        profile: PreprocessProfile = "default",
    ) -> OcrResult:
        if mock_text and mock_text.strip():
            return OcrResult(text=mock_text.strip(), confidence=1.0)

        results = [
            self._read_image(image)
            for _, image in preprocess_variants(image_bytes, upscale=upscale, profile=profile)
        ]
        return _pick_best_result(results)


_easyocr_instance: EasyOcrEngine | None = None


def _build_engine(engine_name: str) -> OcrEngine:
    normalized = engine_name.lower()
    if normalized == "stub":
        return StubOcrEngine()
    if normalized == "tesseract":
        return TesseractOcrEngine()
    if normalized == "easyocr":
        global _easyocr_instance
        try:
            if _easyocr_instance is None:
                _easyocr_instance = EasyOcrEngine()
            return _easyocr_instance
        except Exception as exc:
            logger.warning("EasyOCR unavailable, falling back to tesseract: %s", exc)
            return TesseractOcrEngine()
    raise ValueError(f"Unsupported OCR engine: {engine_name}")


def get_ocr_engine(*, for_video: bool = False) -> OcrEngine:
    engine_name = settings.ocr_engine_video if for_video else settings.ocr_engine
    try:
        return _build_engine(engine_name)
    except ValueError:
        if for_video and engine_name != settings.ocr_engine:
            return _build_engine(settings.ocr_engine)
        raise
