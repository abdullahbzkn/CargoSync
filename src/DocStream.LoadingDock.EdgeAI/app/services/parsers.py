import re
from typing import Literal

from app.models.schemas import ParsedLoadData, ParsedPalletData

ParseMode = Literal["strict", "label"]

SHIPMENT_PATTERN = re.compile(r"(?:SHP-[A-Z0-9-]+|Sevkiyat[:\s]+(\S+))", re.IGNORECASE)
PRODUCT_PATTERN = re.compile(r"(?:PAL-[A-Z0-9-]+|Ürün[:\s]+(\S+))", re.IGNORECASE)
BATCH_PATTERN = re.compile(r"(?:BATCH-[A-Z0-9-]+|Lot[:\s]+(\S+))", re.IGNORECASE)
QUANTITY_PATTERN = re.compile(r"(?:Miktar[:\s]*(\d+(?:\.\d+)?)|QTY[:\s]*(\d+(?:\.\d+)?))", re.IGNORECASE)

LABEL_PRODUCT_PATTERN = re.compile(r"\b(\d{4,}-[A-Z]{2,})\b", re.IGNORECASE)
LABEL_SHIPMENT_PATTERN = re.compile(r"\b([A-Z][\dA-Z]{5,})\b", re.IGNORECASE)
LABEL_QUANTITY_PATTERN = re.compile(r"\b(\d{2,5})\b")


class ParseError(Exception):
    def __init__(self, message: str, raw_text: str):
        super().__init__(message)
        self.raw_text = raw_text


def _normalize_ocr_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip())


def _first_match(pattern: re.Pattern[str], text: str) -> str | None:
    match = pattern.search(text)
    if not match:
        return None
    if match.lastindex:
        for group in match.groups():
            if group:
                return group
    return match.group(0)


def _normalize_product_code(value: str) -> str:
    cleaned = value.strip().upper()
    if cleaned.startswith("PAL-"):
        return cleaned
    if LABEL_PRODUCT_PATTERN.fullmatch(cleaned) or re.match(r"^\d{4,}-[A-Z]{2,}$", cleaned, re.IGNORECASE):
        return f"PAL-{cleaned.upper()}"
    return cleaned


def _normalize_batch_code(value: str) -> str:
    cleaned = value.strip().upper()
    if cleaned.startswith("BATCH-"):
        return cleaned
    return cleaned

def _resolve_shipment_from_override(
    shipment_number: str | None,
    ocr_shipment: str | None,
    *,
    parse_mode: ParseMode = "strict",
) -> str | None:
    if parse_mode == "label" and shipment_number and shipment_number.strip():
        return shipment_number.strip().upper()

    if not shipment_number or not shipment_number.strip():
        return ocr_shipment

    override = shipment_number.strip().upper()
    if not ocr_shipment:
        return override

    ocr_value = ocr_shipment.strip().upper()
    if ocr_value == override:
        return override

    if ocr_value.startswith("SHP-"):
        return ocr_value

    if override.endswith(ocr_value) or ocr_value in override:
        return override

    return ocr_value


def _parse_quantity_strict(text: str) -> float | None:
    quantity_match = QUANTITY_PATTERN.search(text)
    if not quantity_match:
        return None
    quantity_value = next((group for group in quantity_match.groups() if group is not None), None)
    if quantity_value is None:
        return None
    return float(quantity_value)


def _parse_quantity_label(text: str) -> float | None:
    strict = _parse_quantity_strict(text)
    if strict is not None:
        return strict

    excluded: set[str] = set()
    product_match = LABEL_PRODUCT_PATTERN.search(text)
    if product_match:
        product_token = product_match.group(1)
        excluded.add(product_token.split("-", 1)[0])

    candidates: list[float] = []
    for match in LABEL_QUANTITY_PATTERN.finditer(text):
        token = match.group(1)
        if token in excluded:
            continue
        value = float(token)
        if 10 <= value <= 99999:
            candidates.append(value)

    if not candidates:
        return None

    plausible = [value for value in candidates if value <= 5000]
    if plausible:
        return min(plausible)
    return max(candidates)


def _parse_line_fields_strict(line: str) -> tuple[str | None, str | None, str | None, float | None]:
    return (
        _first_match(SHIPMENT_PATTERN, line),
        _first_match(PRODUCT_PATTERN, line),
        _first_match(BATCH_PATTERN, line),
        _parse_quantity_strict(line),
    )


def _parse_line_fields_label(line: str) -> tuple[str | None, str | None, str | None, float | None]:
    shipment = _first_match(SHIPMENT_PATTERN, line) or _first_match(LABEL_SHIPMENT_PATTERN, line)
    product = _first_match(PRODUCT_PATTERN, line) or _first_match(LABEL_PRODUCT_PATTERN, line)
    batch = _first_match(BATCH_PATTERN, line)
    quantity = _parse_quantity_label(line)
    return shipment, product, batch, quantity


def parse_load_text(
    text: str,
    *,
    shipment_number: str | None = None,
    batch_number: str | None = None,
    parse_mode: ParseMode = "strict",
) -> ParsedLoadData:
    normalized = _normalize_ocr_text(text)
    parse_fields = _parse_line_fields_label if parse_mode == "label" else _parse_line_fields_strict
    shipment, product, batch, quantity = parse_fields(normalized)

    resolved_shipment = _resolve_shipment_from_override(
        shipment_number,
        shipment,
        parse_mode=parse_mode,
    )
    resolved_batch = batch or (batch_number.strip() if batch_number else None)

    if product:
        product = _normalize_product_code(product)
    if resolved_batch:
        resolved_batch = _normalize_batch_code(resolved_batch)

    missing = []
    if not resolved_shipment:
        missing.append("shipmentNumber")
    if not product:
        missing.append("productCode")
    if not resolved_batch:
        missing.append("batchNumber")
    if quantity is None:
        missing.append("quantity")

    if missing:
        raise ParseError(f"Could not parse fields: {', '.join(missing)}", text)

    return ParsedLoadData(
        shipmentNumber=resolved_shipment,
        productCode=product,
        batchNumber=resolved_batch,
        quantity=quantity,
    )


def parse_invoice_text(text: str) -> list[ParsedLoadData]:
    normalized = _normalize_ocr_text(text)
    lines = [line.strip() for line in normalized.splitlines() if line.strip()]
    if not lines:
        lines = [normalized] if normalized else []

    if not lines:
        raise ParseError("Invoice text is empty.", text)

    header_shipment: str | None = None
    for line in lines:
        shipment = _first_match(SHIPMENT_PATTERN, line)
        if shipment:
            header_shipment = shipment
            break

    items: list[ParsedLoadData] = []
    for line in lines:
        shipment, product, batch, quantity = _parse_line_fields_strict(line)
        if not product or not batch or quantity is None:
            continue

        resolved_shipment = shipment or header_shipment
        if not resolved_shipment:
            continue

        items.append(
            ParsedLoadData(
                shipmentNumber=resolved_shipment,
                productCode=_normalize_product_code(product),
                batchNumber=_normalize_batch_code(batch),
                quantity=quantity,
            )
        )

    if not items:
        raise ParseError("Could not parse any invoice line items.", text)

    return items


def parse_pallet_text(
    text: str,
    *,
    shipment_number: str | None = None,
    batch_number: str | None = None,
    camera_id: str,
    parse_mode: ParseMode = "strict",
) -> ParsedPalletData:
    parsed = parse_load_text(
        text,
        shipment_number=shipment_number,
        batch_number=batch_number,
        parse_mode=parse_mode,
    )
    return ParsedPalletData(
        shipmentNumber=parsed.shipment_number,
        productCode=parsed.product_code,
        batchNumber=parsed.batch_number,
        quantity=parsed.quantity,
        cameraId=camera_id,
        rawOcrText=text,
    )
