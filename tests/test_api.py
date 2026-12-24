"""Tests for src/api.py FastAPI endpoints."""

import base64
from io import BytesIO
from fastapi.testclient import TestClient
from PIL import Image

from src.api import app

client = TestClient(app)


def test_health_endpoint():
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert isinstance(data["is_mock"], bool)


def test_grade_endpoint_with_valid_image():
    img = Image.new("RGB", (400, 300), color=(220, 200, 180))
    buf = BytesIO()
    img.save(buf, format="JPEG")
    buf.seek(0)

    resp = client.post(
        "/grade",
        files={"file": ("onions.jpg", buf, "image/jpeg")},
        data={"lot_no": "LOT-99", "coin_mm": "27.0"},
    )
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["lot_no"] == "LOT-99"
    assert isinstance(payload["is_mock"], bool)
    assert payload["result"]["total"] >= 0

    pdf_raw = base64.b64decode(payload["pdf_b64"])
    assert pdf_raw.startswith(b"%PDF")

    img_raw = base64.b64decode(payload["annotated_image_b64"])
    assert len(img_raw) > 500


def test_grade_endpoint_rejects_bad_file():
    resp = client.post(
        "/grade",
        files={"file": ("bad.txt", BytesIO(b"not an image"), "text/plain")},
        data={"lot_no": "LOT-BAD"},
    )
    assert resp.status_code == 400
