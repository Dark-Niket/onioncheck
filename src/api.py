"""FastAPI backend for OnionCheck (runs locally or free on Hugging Face Spaces)."""

import base64
from io import BytesIO
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, UnidentifiedImageError

from src import detector, grading, report

app = FastAPI(title="OnionCheck API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "is_mock": detector.IS_MOCK}


@app.post("/grade")
async def grade_image(
    file: UploadFile = File(...),
    lot_no: str = Form("LOT-001"),
    coin_mm: float | None = Form(None),
) -> dict:
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    try:
        image = Image.open(BytesIO(raw)).convert("RGB")
    except (UnidentifiedImageError, OSError, ModuleNotFoundError):
        raise HTTPException(status_code=400, detail="Invalid image file. Please upload a JPG or PNG photo.")

    detections = detector.detect(image)
    result = grading.grade(detections, coin_mm=coin_mm)
    annotated = grading.draw_annotations(image, result["items"])
    pdf_bytes = report.make_report(annotated, result, lot_no=lot_no)

    img_buf = BytesIO()
    annotated.save(img_buf, format="JPEG", quality=88)

    return {
        "is_mock": detector.IS_MOCK,
        "lot_no": lot_no,
        "result": result,
        "annotated_image_b64": base64.b64encode(img_buf.getvalue()).decode("ascii"),
        "pdf_b64": base64.b64encode(pdf_bytes).decode("ascii"),
    }
