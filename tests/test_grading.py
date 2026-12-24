"""Unit tests for src/grading.py and src/detector.py."""

from PIL import Image
from src import detector, grading


def test_mock_detector_sets_is_mock_and_returns_valid_boxes(monkeypatch, tmp_path):
    monkeypatch.setattr(detector, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(detector, "_MODEL", None)
    img = Image.new("RGB", (640, 480), color=(240, 240, 240))
    dets = detector.detect(img)
    assert detector.IS_MOCK is True
    assert len(dets) > 0
    for d in dets:
        x1, y1, x2, y2 = d["box"]
        assert 0 <= x1 < x2 <= 640
        assert 0 <= y1 < y2 <= 480
        assert d["label"] in ("healthy", "rotten", "sprouted", "damaged", "coin")
        assert 0.0 <= d["confidence"] <= 1.0


def test_grade_zero_onions():
    res = grading.grade([])
    assert res["total"] == 0
    assert res["grade_a_pct"] == 0.0
    assert res["urs_pct"] == 0.0
    assert res["rejected_pct"] == 0.0
    assert res["size_measured"] is False
    assert res["counts"] == {"healthy": 0, "rotten": 0, "sprouted": 0, "damaged": 0}


def test_grade_excludes_coin_and_without_size():
    dets = [
        {"box": [0, 0, 100, 100], "label": "healthy", "confidence": 0.9},
        {"box": [110, 0, 210, 100], "label": "rotten", "confidence": 0.85},
        {"box": [220, 0, 260, 40], "label": "coin", "confidence": 0.95},
    ]
    res = grading.grade(dets, coin_mm=None)
    assert res["total"] == 2
    assert res["counts"]["healthy"] == 1
    assert res["counts"]["rotten"] == 1
    assert res["grade_a_pct"] == 50.0
    assert res["urs_pct"] == 0.0
    assert res["rejected_pct"] == 50.0
    assert res["size_measured"] is False


def test_grade_with_coin_separates_grade_a_and_urs():
    # Coin is 50px wide representing 25mm -> 0.5 mm/px
    # Big healthy onion: 120px -> 60mm (>= 45mm -> Grade A)
    # Small healthy onion: 60px -> 30mm (< 45mm -> URS)
    dets = [
        {"box": [0, 0, 120, 120], "label": "healthy", "confidence": 0.92},
        {"box": [130, 0, 190, 60], "label": "healthy", "confidence": 0.89},
        {"box": [200, 0, 250, 50], "label": "coin", "confidence": 0.98},
    ]
    res = grading.grade(dets, coin_mm=25.0)
    assert res["total"] == 2
    assert res["size_measured"] is True
    assert res["grade_a_pct"] == 50.0
    assert res["urs_pct"] == 50.0
    assert res["rejected_pct"] == 0.0
    sizes = [item["size_mm"] for item in res["items"] if item["label"] == "healthy"]
    assert sizes == [60.0, 30.0]
