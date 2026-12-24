"""Onion detector module following docs/CONTRACT.md.

Uses models/best.pt (YOLOv8n) when present. When missing, sets IS_MOCK = True
and returns fixed demo detections so the rest of the app can be tested.
"""

from pathlib import Path
from PIL import Image
import yaml

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT_DIR / "config.yaml"

IS_MOCK = True
_MODEL = None


def _load_config() -> dict:
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    return {}


def _mock_detections(width: int, height: int) -> list[dict]:
    """Return fixed demo detections scaled inside the given image dimensions."""
    samples = [
        (0.08, 0.12, 0.30, 0.38, "healthy", 0.94),
        (0.36, 0.14, 0.58, 0.40, "healthy", 0.91),
        (0.64, 0.15, 0.85, 0.41, "rotten", 0.88),
        (0.12, 0.48, 0.34, 0.75, "sprouted", 0.85),
        (0.42, 0.50, 0.62, 0.74, "damaged", 0.82),
        (0.68, 0.54, 0.80, 0.68, "healthy", 0.79),
        (0.84, 0.74, 0.93, 0.85, "coin", 0.96),
    ]
    detections = []
    for x1, y1, x2, y2, label, conf in samples:
        detections.append(
            {
                "box": [
                    round(x1 * width, 1),
                    round(y1 * height, 1),
                    round(x2 * width, 1),
                    round(y2 * height, 1),
                ],
                "label": label,
                "confidence": conf,
            }
        )
    return detections


def detect(image: Image.Image) -> list[dict]:
    """Detect onions and optional coin in a PIL image."""
    global IS_MOCK, _MODEL

    cfg = _load_config().get("detector", {})
    model_rel = cfg.get("model_path", "models/best.pt")
    conf_thresh = float(cfg.get("confidence_threshold", 0.25))
    model_path = ROOT_DIR / model_rel

    if not model_path.exists():
        IS_MOCK = True
        return _mock_detections(image.width, image.height)

    IS_MOCK = False
    if _MODEL is None:
        from ultralytics import YOLO

        _MODEL = YOLO(str(model_path))

    results = _MODEL.predict(image, conf=conf_thresh, device="cpu", verbose=False)
    detections: list[dict] = []
    for r in results:
        names = r.names
        for box in r.boxes:
            xyxy = box.xyxy[0].tolist()
            cls_id = int(box.cls[0].item())
            conf = float(box.conf[0].item())
            detections.append(
                {
                    "box": [round(float(v), 1) for v in xyxy],
                    "label": str(names[cls_id]),
                    "confidence": round(conf, 3),
                }
            )
    return detections
