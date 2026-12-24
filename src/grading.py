"""Onion grading and optional coin-based size estimation (docs/CONTRACT.md)."""

from pathlib import Path
from PIL import Image, ImageDraw
import yaml

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT_DIR / "config.yaml"

ONION_CLASSES = ("healthy", "rotten", "sprouted", "damaged")
REJECTED_CLASSES = ("rotten", "sprouted", "damaged")

LABEL_COLORS = {
    "healthy": (34, 197, 94),
    "urs": (234, 179, 8),
    "rotten": (239, 68, 68),
    "sprouted": (249, 115, 22),
    "damaged": (168, 85, 247),
    "coin": (59, 130, 246),
}


def _load_config() -> dict:
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    return {}


def _box_diameter_px(box: list[float]) -> float:
    x1, y1, x2, y2 = box
    return max(0.0, float(x2) - float(x1), float(y2) - float(y1))


def grade(detections: list[dict], coin_mm: float | None = None) -> dict:
    """Compute counts, Grade A / URS / Rejected percentages, and per-item reasons."""
    cfg = _load_config()
    grading_cfg = cfg.get("grading", {})
    reasons_cfg = cfg.get("reasons", {})
    grade_a_min_mm = float(grading_cfg.get("grade_a_min_mm", 45.0))

    coin_det = None
    if coin_mm is not None and coin_mm > 0:
        coins = [d for d in detections if d.get("label") == "coin"]
        if coins:
            coin_det = max(coins, key=lambda d: float(d.get("confidence", 0.0)))

    mm_per_px: float | None = None
    if coin_det is not None:
        coin_px = _box_diameter_px(coin_det["box"])
        if coin_px > 0:
            mm_per_px = float(coin_mm) / coin_px

    size_measured = mm_per_px is not None
    counts = {cls: 0 for cls in ONION_CLASSES}
    grade_a_count = 0
    urs_count = 0
    rejected_count = 0
    items: list[dict] = []

    for det in detections:
        label = det.get("label", "")
        if label == "coin":
            items.append(
                {
                    **det,
                    "size_mm": round(float(coin_mm), 1) if size_measured else None,
                    "reason": reasons_cfg.get("coin", "Reference coin"),
                }
            )
            continue

        if label not in counts:
            continue

        counts[label] += 1
        size_mm = (
            round(_box_diameter_px(det["box"]) * mm_per_px, 1)
            if mm_per_px is not None
            else None
        )

        if label == "healthy":
            if size_measured and size_mm is not None and size_mm < grade_a_min_mm:
                urs_count += 1
                reason = reasons_cfg.get("urs", f"Undersized (< {grade_a_min_mm:.0f} mm)")
            else:
                grade_a_count += 1
                reason = reasons_cfg.get("healthy", "Healthy onion")
        else:
            rejected_count += 1
            reason = reasons_cfg.get(label, f"Rejected ({label})")

        items.append({**det, "size_mm": size_mm, "reason": reason})

    total = sum(counts.values())
    if total == 0:
        grade_a_pct = 0.0
        urs_pct = 0.0
        rejected_pct = 0.0
    else:
        grade_a_pct = round(grade_a_count / total * 100.0, 1)
        urs_pct = round(urs_count / total * 100.0, 1) if size_measured else 0.0
        rejected_pct = round(rejected_count / total * 100.0, 1)

    return {
        "total": total,
        "counts": counts,
        "grade_a_pct": grade_a_pct,
        "urs_pct": urs_pct,
        "rejected_pct": rejected_pct,
        "size_measured": size_measured,
        "items": items,
    }


def draw_annotations(image: Image.Image, items: list[dict]) -> Image.Image:
    """Draw bounding boxes and short labels/reasons onto a copy of the image."""
    annotated = image.convert("RGB").copy()
    draw = ImageDraw.Draw(annotated)
    line_width = max(2, min(annotated.width, annotated.height) // 200)

    for item in items:
        x1, y1, x2, y2 = item["box"]
        label = item.get("label", "unknown")
        reason = item.get("reason", label)
        color_key = "urs" if "Undersized" in reason else label
        color = LABEL_COLORS.get(color_key, (255, 255, 255))

        draw.rectangle([x1, y1, x2, y2], outline=color, width=line_width)
        tag = f"{label}: {reason}" if label != "healthy" else reason
        if item.get("size_mm") is not None and label != "coin":
            tag = f"{tag} ({item['size_mm']}mm)"

        text_y = max(0, y1 - 16)
        draw.rectangle([x1, text_y, min(annotated.width, x1 + len(tag) * 6 + 6), text_y + 15], fill=color)
        draw.text((x1 + 3, text_y + 2), tag, fill=(0, 0, 0))

    return annotated
