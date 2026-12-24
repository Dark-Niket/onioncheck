"""Tests for src/report.py."""

from PIL import Image
from src import detector, grading, report


def test_make_report_returns_valid_pdf_bytes():
    img = Image.new("RGB", (640, 480), color=(230, 230, 230))
    dets = detector.detect(img)
    res = grading.grade(dets)
    annotated = grading.draw_annotations(img, res["items"])
    pdf_bytes = report.make_report(annotated, res, lot_no="LOT-2026-01")

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 1000
