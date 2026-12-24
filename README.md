# OnionCheck: batch onion quality grading (SIH26031)

One photo of spread-out onions gives boxes with reasons, a defect count, Grade A % / URS % and a PDF report.

## Stack (100% Free)
- **Mobile / Web App:** Flutter (`app/`)
- **Backend API & Grading:** FastAPI + YOLOv8n + Pillow + fpdf2 (`src/`)
- **Free Cloud Hosting:** Hugging Face Spaces (Docker, 16 GB RAM free)
- **Free Training:** Google Colab (T4 GPU) using `notebooks/train_yolov8n_colab.ipynb`

## Run Locally

### 1. Start the FastAPI backend
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn src.api:app --host 0.0.0.0 --port 7860
```
If `models/best.pt` is missing, the API runs in **demo mode** (`IS_MOCK = True`) and marks results with `"DEMO DATA, not a real result"`.

### 2. Run the Flutter app
```bash
cd app
flutter pub get
flutter run -d linux   # or -d chrome, or connected Android phone
```
In the app's **Backend URL** field, keep `http://127.0.0.1:7860` for local testing, or paste your Hugging Face Space URL for mobile testing.

### 3. Run backend tests
```bash
.venv/bin/pytest -v
```

## Deploy Backend Free to Hugging Face Spaces
1. Create a new **Docker** Space on Hugging Face (Blank template).
2. Push `Dockerfile`, `requirements.txt`, `config.yaml`, `src/`, and `models/` to the Space repo.
3. Use the Space's public URL in the Flutter app.

## Note
Ultralytics YOLO is AGPL-3.0 licensed. Fine for a student project; check before any closed or commercial use.
