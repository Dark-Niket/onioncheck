# Blueprint

## Problem
Onion grading at procurement centres is subjective and causes disputes (SIH26031).

## Core scope (build first)
1. Detect every onion in a photo and label it healthy, rotten, sprouted or damaged.
2. Draw boxes with the reason for rejection.
3. Counts, defect %, Grade A %, URS %.
4. PDF report with photo, date, lot number and results.

## Stretch (only after core works)
- Size estimate using a coin (undersized check).
- Second photo of the turned onions, shown side by side.
- Comparison with a general AI on the same test photos.

## Flow
photo (Flutter app) -> POST /grade (FastAPI) -> src/detector.py (YOLOv8n) -> src/grading.py -> src/report.py (PDF) -> Flutter UI + PDF download

## Stack
- **Frontend:** Flutter 3.x (Android / Web / Linux)
- **Backend:** Python 3.11, FastAPI, Uvicorn, Ultralytics YOLOv8n, Pillow, fpdf2, pytest
- **Training & Hosting (100% Free):** Training on Google Colab (free T4 GPU). Backend hosted free on Hugging Face Spaces (16 GB RAM, 2 vCPU) or run locally on laptop CPU.

## Folders
app/ (Flutter app), src/ (FastAPI + logic), data/ (not committed), models/best.pt, notebooks/, tests/, docs/, sample_images/

## Grading rules (ASSUMPTIONS, keep in config.yaml)
- Grade A: healthy, and at least 45 mm when size is measured.
- URS: treated here as healthy but below that size; 0 and labelled "not measured" without size.
- Rejected: rotten, sprouted, damaged.
- Percentages are by onion count, not weight.
Confirm the official Grade A and URS definitions with a mentor or procurement source before presenting.

## Limits
A top view misses the underside and internal rot. Touching onions may be missed. Show both in the app.
