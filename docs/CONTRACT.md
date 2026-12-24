# Interface contract and ownership

    detect(image: PIL.Image.Image) -> list[dict]
    # {"box": [x1,y1,x2,y2], "label": "healthy|rotten|sprouted|damaged|coin", "confidence": 0.0-1.0}

    grade(detections: list[dict], coin_mm: float | None = None) -> dict
    # {"total": int, "counts": {label: int}, "grade_a_pct": float, "urs_pct": float,
    #  "rejected_pct": float, "size_measured": bool, "items": [detection + "reason", "size_mm"]}
    # "total" and counts exclude coins. total == 0 gives 0.0 percentages.

    make_report(image: PIL.Image.Image, result: dict, lot_no: str) -> bytes   # PDF, image already has boxes

    # FastAPI endpoints (src/api.py):
    # GET  /health -> {"status": "ok", "is_mock": bool}
    # POST /grade  (multipart: file, lot_no: str, coin_mm: float | None)
    #              -> {"is_mock": bool, "result": dict, "annotated_image_b64": str, "pdf_b64": str}

If models/best.pt is missing, detect() returns fixed mock detections and sets detector.IS_MOCK = True.
The app must then show "DEMO DATA, not a real result" on screen and in the report.

## Ownership
- Dev 1: src/detector.py, src/grading.py, config.yaml, notebooks/, models/, tests/test_grading.py
- Dev 2: app/ (Flutter), src/api.py, src/report.py, tests/test_report.py, tests/test_api.py, README.md, docs/DEMO.md, Dockerfile
- Shared (change through a PR, tell the other dev): requirements.txt, docs/CONTRACT.md
- docs/TASKS.md: tick only your own lines.
