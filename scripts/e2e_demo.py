#!/usr/bin/env python3
"""End-to-end demo: invoice OCR -> pallet OCR -> match/mismatch verification."""

from __future__ import annotations

import argparse
import sys
import time
import uuid
from pathlib import Path

import httpx
from PIL import Image, ImageDraw, ImageFont


def create_test_image(text: str, path: Path) -> Path:
    image = Image.new("RGB", (900, 220), color="white")
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype("arial.ttf", 28)
    except OSError:
        font = ImageFont.load_default()
    draw.text((20, 20), text, fill="black", font=font)
    image.save(path)
    return path


def check_health(client: httpx.Client, edge_url: str, api_url: str) -> None:
    edge = client.get(f"{edge_url}/health")
    edge.raise_for_status()
    api = client.get(f"{api_url}/health")
    api.raise_for_status()
    metrics = client.get(f"{edge_url}/metrics")
    metrics.raise_for_status()
    print(f"[OK] Edge-AI health: {edge.json()}")
    print(f"[OK] .NET API health: {api.json()}")
    print(f"[OK] Edge-AI metrics: ocrEngine={metrics.json().get('ocrEngine')}")


def post_invoice(client: httpx.Client, edge_url: str, image_path: Path, mock_text: str) -> dict:
    with image_path.open("rb") as file:
        response = client.post(
            f"{edge_url}/ocr/invoice",
            files={"file": (image_path.name, file, "image/png")},
            data={"mock_text": mock_text},
        )
    response.raise_for_status()
    payload = response.json()
    print(f"[OK] Invoice OCR parsed {payload['itemCount']} item(s)")
    return payload


def post_pallet(
    client: httpx.Client,
    edge_url: str,
    image_path: Path,
    mock_text: str,
    shipment_number: str | None = None,
) -> dict:
    data = {"mock_text": mock_text}
    if shipment_number:
        data["shipment_number"] = shipment_number

    with image_path.open("rb") as file:
        response = client.post(
            f"{edge_url}/ocr/pallet",
            files={"file": (image_path.name, file, "image/png")},
            data=data,
        )
    response.raise_for_status()
    return response.json()


def assert_match(result: dict, expected: str, label: str) -> None:
    api_response = result.get("apiResponse") or {}
    match_result = api_response.get("matchResult")
    if match_result != expected:
        raise AssertionError(f"{label}: expected {expected}, got {match_result} ({api_response})")
    print(f"[OK] {label}: matchResult={match_result}")


def optional_folder_test(client: httpx.Client, edge_url: str, inbox_dir: Path, mock_text: str) -> None:
    if not inbox_dir.exists():
        print("[SKIP] Folder watcher test (inbox dir missing)")
        return

    image_path = inbox_dir / f"e2e-folder-{uuid.uuid4().hex[:8]}.png"
    create_test_image(mock_text, image_path)
    print(f"[INFO] Dropped folder test image: {image_path}")

    for _ in range(12):
        time.sleep(2)
        if not image_path.exists():
            print("[OK] Folder watcher consumed inbox image")
            return

    health = client.get(f"{edge_url}/health").json()
    print(f"[WARN] Folder watcher did not consume image within timeout. health={health}")


def optional_demo_jobs_test(client: httpx.Client, edge_url: str) -> None:
    jobs = client.get(f"{edge_url}/demo/jobs")
    jobs.raise_for_status()
    print(f"[OK] Demo jobs endpoint: {len(jobs.json())} recent job(s)")


def main() -> int:
    parser = argparse.ArgumentParser(description="DocStream Loading Dock E2E demo")
    parser.add_argument("--api-url", default="http://localhost:5095")
    parser.add_argument("--edge-url", default="http://localhost:8000")
    parser.add_argument("--shipment", default="SHP-DEMO")
    parser.add_argument("--skip-folder-test", action="store_true")
    args = parser.parse_args()

    suffix = uuid.uuid4().hex[:6].upper()
    shipment = f"{args.shipment}-{suffix}"
    product_match = f"PAL-{suffix[:3]}"
    product_mismatch = f"PAL-999"
    batch = f"BATCH-{suffix[:3]}"

    invoice_text = (
        f"Sevkiyat: {shipment}\n"
        f"{product_match} {batch} Miktar: 10\n"
        f"PAL-ALT BATCH-ALT Miktar: 5"
    )
    pallet_match_text = f"{shipment} {product_match} {batch} QTY: 10"
    pallet_mismatch_text = f"{shipment} {product_mismatch} {batch} QTY: 10"

    temp_dir = Path("scripts/.e2e_tmp")
    temp_dir.mkdir(parents=True, exist_ok=True)
    invoice_image = temp_dir / "invoice.png"
    pallet_image = temp_dir / "pallet.png"
    create_test_image(invoice_text, invoice_image)
    create_test_image(pallet_match_text, pallet_image)

    inbox_dir = Path("src/DocStream.LoadingDock.EdgeAI/data/camera_inbox")

    print("=== DocStream E2E Demo ===")
    print(f"Shipment: {shipment}")
    print("Operator panel (manual check): http://localhost:5173")
    print()

    try:
        with httpx.Client(timeout=30.0) as client:
            check_health(client, args.edge_url, args.api_url)
            post_invoice(client, args.edge_url, invoice_image, invoice_text)

            match_result = post_pallet(client, args.edge_url, pallet_image, pallet_match_text, shipment)
            assert_match(match_result, "Match", "Pallet match")

            mismatch_result = post_pallet(client, args.edge_url, pallet_image, pallet_mismatch_text, shipment)
            assert_match(mismatch_result, "Mismatch", "Pallet mismatch")

            latest = client.get(f"{args.api_url}/api/scanned-loads/latest")
            latest.raise_for_status()
            print(f"[OK] Latest scan: {latest.json().get('matchResult')}")

            if not args.skip_folder_test:
                folder_text = f"{shipment} {product_match} {batch} QTY: 10"
                optional_folder_test(client, args.edge_url, inbox_dir, folder_text)

            optional_demo_jobs_test(client, args.edge_url)

        print()
        print("=== RESULT: PASS ===")
        print("Open http://localhost:5173 and confirm green/red operator panel alerts.")
        return 0
    except Exception as exc:
        print()
        print(f"=== RESULT: FAIL ===")
        print(exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
