# Dev 2 Handoff — OnionCheck (SIH26031)

## 1. Current Repository State
- **GitHub Repo:** `https://github.com/Dark-Niket/onioncheck` (private, `main` branch up to date)
- **Stack:** Flutter (`app/`) + FastAPI (`src/api.py`) + YOLOv8n (`src/detector.py`) + Grading (`src/grading.py`) + PDF Report (`src/report.py`)
- **Model Status:** `models/best.pt` (6.3 MB) is trained on the public Roboflow `onions-detection-gt9ir` dataset (`healthy` class, `mAP50 = 1.0`, `mAP50-95 = 0.983` on 46 test images; see `docs/RESULTS.md`).
  - *Note:* To grade `rotten`, `sprouted`, `damaged`, and `coin` in real procurement lots, collect & label those classes per `docs/DATA_GUIDE.md` and retrain using `notebooks/train_yolov8n_colab.ipynb`.

## 2. Local Run Instructions
### Backend (Terminal 1)
```bash
.venv/bin/uvicorn src.api:app --host 0.0.0.0 --port 7860
```
### Flutter App (Terminal 2)
```bash
cd app
flutter run -d linux   # or -d chrome, or connected Android phone
```
### Tests
```bash
.venv/bin/pytest -v
cd app && flutter analyze && flutter test
```

## 3. Free Cloud Backend Deployment (Hugging Face Spaces)
1. Create a free **Docker** Space on Hugging Face.
2. Push `Dockerfile`, `requirements.txt`, `config.yaml`, `src/`, and `models/` to the Space repo.
3. Paste the Space URL (e.g. `https://<user>-onioncheck.hf.space`) into the **Backend API URL** field in the Flutter app.

## 4. Signed Android Release & CI/CD
- **Keystore:** Generated locally at `/home/testuser/.android/onioncheck-release.jks` (not committed).
- **GitHub Secrets Configured:** `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_PASSWORD`, `ANDROID_KEY_ALIAS`.
- **Workflow:** `.github/workflows/release-apk.yml` runs Python + Flutter tests, signs split-per-ABI APKs (`arm64-v8a`, `armeabi-v7a`, `x86_64`), and publishes a GitHub Release on any `v*` tag (or manual `workflow_dispatch`).

## 5. Remaining Joint Tasks (`docs/TASKS.md`)
- `T1`: Verify real model on both laptops / physical Android phone.
- `T2`: Test on 10 new real onion photos and record failure cases.
- `T3`: Final fresh-clone verification before SIH presentation.
