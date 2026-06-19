import logging
import re
from typing import Literal

import cv2
import numpy as np
import pytesseract
from PIL import Image

logger = logging.getLogger(__name__)

OSD_ROTATE_PATTERN = re.compile(r"Rotate:\s*(\d+)", re.IGNORECASE)
PreprocessProfile = Literal["default", "video", "webcam"]
VariantName = Literal["clahe", "adaptive", "sharpen"]


def _decode_image(image_bytes: bytes) -> np.ndarray:
    array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(array, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Uploaded file is not a valid image.")
    return image


def _upscale_if_needed(image: np.ndarray, *, min_short_edge: int) -> np.ndarray:
    height, width = image.shape[:2]
    short_edge = min(height, width)
    if short_edge >= min_short_edge:
        return image
    scale = min_short_edge / short_edge
    return cv2.resize(
        image,
        (int(width * scale), int(height * scale)),
        interpolation=cv2.INTER_CUBIC,
    )


def _apply_clahe(gray: np.ndarray) -> np.ndarray:
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    return clahe.apply(gray)


def _correct_rotation(gray: np.ndarray) -> np.ndarray:
    try:
        osd = pytesseract.image_to_osd(gray, output_type=pytesseract.Output.STRING)
        match = OSD_ROTATE_PATTERN.search(osd)
        if not match:
            return gray

        angle = int(match.group(1))
        if angle in (0, 360):
            return gray
        if angle == 90:
            return cv2.rotate(gray, cv2.ROTATE_90_CLOCKWISE)
        if angle == 180:
            return cv2.rotate(gray, cv2.ROTATE_180)
        if angle == 270:
            return cv2.rotate(gray, cv2.ROTATE_90_COUNTERCLOCKWISE)
    except Exception:
        logger.debug("OSD rotation correction skipped", exc_info=True)
    return gray


def _to_gray(image: np.ndarray, profile: PreprocessProfile, *, upscale: bool) -> np.ndarray:
    min_edge = 1200 if profile in {"video", "webcam"} else (600 if upscale else 0)
    scaled = _upscale_if_needed(image, min_short_edge=min_edge) if min_edge else image
    gray = cv2.cvtColor(scaled, cv2.COLOR_BGR2GRAY)
    return _correct_rotation(gray)


def _variant_adaptive(gray: np.ndarray) -> np.ndarray:
    return cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        11,
    )


def _variant_sharpen(gray: np.ndarray) -> np.ndarray:
    denoised = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
    kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
    return cv2.filter2D(denoised, -1, kernel)


def preprocess_for_ocr(
    image_bytes: bytes,
    *,
    upscale: bool = False,
    profile: PreprocessProfile = "default",
    variant: VariantName = "clahe",
) -> Image.Image:
    image = _decode_image(image_bytes)
    gray = _to_gray(image, profile, upscale=upscale)

    if variant == "adaptive":
        processed = _variant_adaptive(gray)
    elif variant == "sharpen":
        processed = _variant_sharpen(gray)
    else:
        processed = _apply_clahe(gray)

    return Image.fromarray(processed)


def preprocess_variants(
    image_bytes: bytes,
    *,
    upscale: bool = False,
    profile: PreprocessProfile = "default",
) -> list[tuple[VariantName, Image.Image]]:
    image = _decode_image(image_bytes)
    gray = _to_gray(image, profile, upscale=upscale)
    return [
        ("clahe", Image.fromarray(_apply_clahe(gray))),
        ("adaptive", Image.fromarray(_variant_adaptive(gray))),
        ("sharpen", Image.fromarray(_variant_sharpen(gray))),
    ]
