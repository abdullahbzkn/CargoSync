from dataclasses import dataclass

import cv2
import numpy as np


@dataclass(frozen=True)
class RoiCrop:
    name: str
    image_bytes: bytes


def _encode_jpeg(image: np.ndarray, quality: int = 92) -> bytes | None:
    success, encoded = cv2.imencode(".jpg", image, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
    if not success:
        return None
    return encoded.tobytes()


def _center_crop(frame: np.ndarray, ratio: float = 0.6) -> np.ndarray:
    height, width = frame.shape[:2]
    crop_h = int(height * ratio)
    crop_w = int(width * ratio)
    y0 = (height - crop_h) // 2
    x0 = (width - crop_w) // 2
    return frame[y0 : y0 + crop_h, x0 : x0 + crop_w]


def _detect_label_regions(frame: np.ndarray, max_regions: int = 3) -> list[np.ndarray]:
    height, width = frame.shape[:2]
    min_area = (height * width) * 0.01
    max_area = (height * width) * 0.65

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    _, binary = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 7))
    closed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=2)

    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    candidates: list[tuple[float, np.ndarray]] = []

    for contour in contours:
        area = cv2.contourArea(contour)
        if area < min_area or area > max_area:
            continue
        x, y, w, h = cv2.boundingRect(contour)
        aspect = w / max(h, 1)
        if aspect < 0.4 or aspect > 6.0:
            continue
        pad = 8
        x0 = max(x - pad, 0)
        y0 = max(y - pad, 0)
        x1 = min(x + w + pad, width)
        y1 = min(y + h + pad, height)
        crop = frame[y0:y1, x0:x1]
        if crop.size == 0:
            continue
        candidates.append((area, crop))

    candidates.sort(key=lambda item: item[0], reverse=True)
    return [crop for _, crop in candidates[:max_regions]]


def extract_roi_crops(frame_bytes: bytes) -> list[RoiCrop]:
    array = np.frombuffer(frame_bytes, dtype=np.uint8)
    frame = cv2.imdecode(array, cv2.IMREAD_COLOR)
    if frame is None:
        return []

    crops: list[RoiCrop] = []
    full = _encode_jpeg(frame)
    if full:
        crops.append(RoiCrop(name="full", image_bytes=full))

    center = _center_crop(frame)
    center_bytes = _encode_jpeg(center)
    if center_bytes:
        crops.append(RoiCrop(name="center", image_bytes=center_bytes))

    for index, region in enumerate(_detect_label_regions(frame)):
        encoded = _encode_jpeg(region)
        if encoded:
            crops.append(RoiCrop(name=f"label_{index}", image_bytes=encoded))

    return crops
