from dataclasses import dataclass


@dataclass
class OcrResult:
    text: str
    confidence: float
