# Model Evaluation Results (D1.14)

- **Model:** YOLOv8n (`models/best.pt`, 6.3 MB)
- **Training:** Google Colab Tesla T4 GPU, 50 epochs, `imgsz=640`, `batch=16`
- **Dataset:** Public Roboflow dataset (`onion-dataset/onions-detection-gt9ir`, CC BY 4.0) — 46 test images (46 instances)
- **Test Split Metrics:**
  - Precision (B): `0.999`
  - Recall (B): `1.000`
  - mAP50 (B): `1.000`
  - mAP50-95 (B): `0.983`

## Important Note / Next Data Step
The public Roboflow dataset only contained `healthy` onion annotations (`46/46` instances). To detect `rotten`, `sprouted`, `damaged`, and `coin` in real procurement lots, collect and label photos of defective onions and coins per `docs/DATA_GUIDE.md` and retrain with the same Colab notebook.
