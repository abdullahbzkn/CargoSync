import logging

import cv2
import numpy as np

logger = logging.getLogger(__name__)

_pyzbar_import_error: Exception | None = None

try:
    from pyzbar.pyzbar import decode as decode_barcodes
    from pyzbar.pyzbar import ZBarSymbol
except Exception as exc:  # pragma: no cover - optional native dependency
    decode_barcodes = None
    ZBarSymbol = None
    _pyzbar_import_error = exc


def read_barcodes(image_bytes: bytes) -> list[str]:
    if decode_barcodes is None:
        logger.debug("pyzbar unavailable: %s", _pyzbar_import_error)
        return []

    array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(array, cv2.IMREAD_GRAYSCALE)
    if image is None:
        return []

    try:
        symbols = [ZBarSymbol.CODE128, ZBarSymbol.CODE39, ZBarSymbol.EAN13, ZBarSymbol.I25]
        decoded = decode_barcodes(image, symbols=symbols)
    except Exception:
        logger.debug("Barcode decode failed", exc_info=True)
        return []

    values: list[str] = []
    seen: set[str] = set()
    for item in decoded:
        text = item.data.decode("utf-8", errors="ignore").strip()
        if text and text not in seen:
            seen.add(text)
            values.append(text)
    return values
