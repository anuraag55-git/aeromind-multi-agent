"""Vision Agent interface — mock analyzer (no real VLM in local demo)."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def analyze_inspection_image(image_path: str) -> dict[str, Any]:
    """
    Analyze an inspection image at the given path.

    LOCAL DEMO: This is a placeholder/mock analyzer — it does NOT use a real
    vision-language model. It validates the file exists and returns simulated
    findings so the multi-agent workflow remains testable without a VLM API.
    """
    path = Path(image_path)
    if not path.exists():
        return {
            "success": False,
            "error": f"Image not found: {image_path}",
            "analyzer": "mock",
        }

    suffix = path.suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png", ".webp", ".bmp"}:
        return {
            "success": False,
            "error": f"Unsupported image format: {suffix}",
            "analyzer": "mock",
        }

    # Simulated findings based on filename heuristics (clearly labeled as mock)
    name = path.stem.lower()
    findings = []
    if "roof" in name or "warehouse" in name:
        findings = [
            {"label": "surface_wear", "confidence": 0.72, "note": "Simulated: possible membrane wear on roof section"},
            {"label": "debris", "confidence": 0.58, "note": "Simulated: minor debris near gutter line"},
        ]
    elif "crack" in name or "damage" in name:
        findings = [
            {"label": "structural_crack", "confidence": 0.81, "note": "Simulated: linear crack detected in surface"},
        ]
    else:
        findings = [
            {"label": "no_critical_defect", "confidence": 0.65, "note": "Simulated: no critical defects detected in general scan"},
        ]

    return {
        "success": True,
        "analyzer": "mock",
        "image_path": str(path.resolve()),
        "file_size_bytes": path.stat().st_size,
        "findings": findings,
        "disclaimer": "MOCK ANALYSIS — replace analyze_inspection_image() with a real VLM for production use.",
    }
