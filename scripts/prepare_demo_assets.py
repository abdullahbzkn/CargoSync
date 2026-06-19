#!/usr/bin/env python3
"""Generate demo assets for live presentation (invoice PNG, pallet label PNG, demo MP4)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SHIPMENT = "SHP-SUNUM-001"
PRODUCT_MATCH = "PAL-ALPHA"
BATCH = "BATCH-01"
INVOICE_TEXT = f"Sevkiyat: {SHIPMENT}\n{PRODUCT_MATCH} {BATCH} Miktar: 10"
PALLET_TEXT = f"{SHIPMENT} {PRODUCT_MATCH} {BATCH} QTY: 10"

DEFAULT_OUTPUT = Path("docs/assets")
INVOICE_NAME = "invoice.png"
PALLET_NAME = "pallet-label.png"
VIDEO_NAME = "pallet-demo.mp4"


def _load_font(size: int):
    from PIL import ImageFont

    for candidate in ("arial.ttf", "Arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def create_text_image(
    text: str,
    path: Path,
    *,
    width: int = 900,
    height: int = 220,
    font_size: int = 28,
) -> Path:
    from PIL import Image, ImageDraw

    image = Image.new("RGB", (width, height), color="white")
    draw = ImageDraw.Draw(image)
    font = _load_font(font_size)
    draw.text((20, 20), text, fill="black", font=font)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)
    return path


def create_demo_video(pallet_png: Path, output_path: Path, *, duration: int, fps: float) -> Path:
    import cv2
    import numpy as np
    from PIL import Image

    frame_count = max(int(duration * fps), 1)
    pil_image = Image.open(pallet_png).convert("RGB")
    frame_rgb = np.array(pil_image)
    frame_bgr = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2BGR)
    height, width = frame_bgr.shape[:2]

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
    if not writer.isOpened():
        raise RuntimeError(f"Could not open video writer for {output_path}")

    try:
        for _ in range(frame_count):
            writer.write(frame_bgr)
    finally:
        writer.release()

    return output_path


def check_dependencies() -> None:
    missing: list[str] = []
    try:
        import PIL  # noqa: F401
    except ImportError:
        missing.append("pillow")
    try:
        import cv2  # noqa: F401
    except ImportError:
        missing.append("opencv-python-headless")

    if missing:
        packages = " ".join(missing)
        print(f"Missing dependencies: {packages}", file=sys.stderr)
        print(f"Install with: pip install {packages}", file=sys.stderr)
        sys.exit(1)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate DocStream demo presentation assets.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"Output directory (default: {DEFAULT_OUTPUT})",
    )
    parser.add_argument("--duration", type=int, default=10, help="Demo video duration in seconds (default: 10)")
    parser.add_argument("--fps", type=float, default=1.0, help="Demo video frames per second (default: 1)")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    check_dependencies()

    output_dir = args.output_dir
    invoice_path = output_dir / INVOICE_NAME
    pallet_path = output_dir / PALLET_NAME
    video_path = output_dir / VIDEO_NAME

    print("=== DocStream Demo Asset Generator ===")
    print(f"Shipment: {SHIPMENT}")
    print(f"Output:   {output_dir.resolve()}")
    print()

    create_text_image(INVOICE_TEXT, invoice_path, width=1280, height=320, font_size=42)
    print(f"[OK] {invoice_path}")

    create_text_image(PALLET_TEXT, pallet_path, width=1280, height=360, font_size=52)
    print(f"[OK] {pallet_path}")

    create_demo_video(pallet_path, video_path, duration=args.duration, fps=args.fps)
    print(f"[OK] {video_path} ({args.duration}s @ {args.fps} fps)")

    print()
    print("Example curl commands:")
    print(
        f'  curl -X POST http://localhost:8000/ocr/invoice '
        f'-F "file=@{invoice_path.as_posix()}" '
        f'-F "mock_text={INVOICE_TEXT.replace(chr(10), " ")}"'
    )
    print(
        f'  curl -X POST http://localhost:8000/ocr/pallet '
        f'-F "file=@{pallet_path.as_posix()}" '
        f'-F "mock_text={PALLET_TEXT}" '
        f'-F "shipment_number={SHIPMENT}"'
    )
    print()
    print("Video upload: panel -> Video Yukle ->", video_path)
    print("=== DONE ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
