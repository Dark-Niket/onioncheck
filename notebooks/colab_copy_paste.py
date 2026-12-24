# ==============================================================================
# OnionCheck YOLOv8n Training Script for Google Colab (Copy & Paste)
# ==============================================================================
# Before running:
#   1. Open https://colab.research.google.com/ -> New notebook
#   2. Menu: Runtime -> Change runtime type -> T4 GPU -> Save
#   3. Prepare your Roboflow / CVAT export in YOLOv8 format as a .zip file
#      with train / val / test folders.
# ==============================================================================

# --- CELL 1: Install Ultralytics and check GPU ---
!pip install -q ultralytics
import torch
print("CUDA available:", torch.cuda.is_available())
if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0))


# --- CELL 2: Upload your dataset .zip and unzip it ---
from google.colab import files
import glob, os

uploaded = files.upload()  # Select your exported YOLO dataset .zip
os.makedirs("/content/dataset", exist_ok=True)
zip_files = glob.glob("*.zip")
assert zip_files, "No .zip file uploaded!"
!unzip -q "{zip_files[0]}" -d /content/dataset
!ls -la /content/dataset


# --- CELL 3: Auto-detect folder layout & write/fix data.yaml ---
from pathlib import Path
import yaml

root = Path("/content/dataset")
# Find where train/images or images/train actually lives
train_candidates = list(root.rglob("train/images")) + list(root.rglob("images/train"))
assert train_candidates, f"Could not find train images under {root}. Run !find /content/dataset -maxdepth 3"

train_dir = train_candidates[0]
# Determine base dataset root and val/test paths
if train_dir.name == "images":  # Roboflow layout: <base>/train/images, <base>/valid/images
    base_dir = train_dir.parent.parent
    val_dir = base_dir / ("valid/images" if (base_dir / "valid/images").exists() else "val/images")
    test_dir = base_dir / "test/images"
else:  # Standard YOLO layout: <base>/images/train, <base>/images/val
    base_dir = train_dir.parent.parent
    val_dir = base_dir / "images/val"
    test_dir = base_dir / "images/test"

# Keep Roboflow's existing class names if data.yaml already exists
existing_yaml = base_dir / "data.yaml"
if existing_yaml.exists():
    cfg = yaml.safe_load(existing_yaml.read_text()) or {}
    names = cfg.get("names", {0: "healthy", 1: "rotten", 2: "sprouted", 3: "damaged", 4: "coin"})
else:
    names = {0: "healthy", 1: "rotten", 2: "sprouted", 3: "damaged", 4: "coin"}

fixed_cfg = {
    "path": str(base_dir),
    "train": str(train_dir.relative_to(base_dir)),
    "val": str(val_dir.relative_to(base_dir)) if val_dir.exists() else str(train_dir.relative_to(base_dir)),
    "names": names,
}
if test_dir.exists():
    fixed_cfg["test"] = str(test_dir.relative_to(base_dir))

with open("/content/dataset/data.yaml", "w") as f:
    yaml.safe_dump(fixed_cfg, f, sort_keys=False)

print(open("/content/dataset/data.yaml").read())


# --- CELL 4: Train YOLOv8n ---
from ultralytics import YOLO

model = YOLO("yolov8n.pt")
results = model.train(
    data="/content/dataset/data.yaml",
    epochs=50,
    imgsz=640,
    batch=16,
    patience=15,
    project="/content/runs",
    name="onioncheck",
)


# --- CELL 5: Evaluate on test split & download best.pt ---
best_model = YOLO("/content/runs/onioncheck/weights/best.pt")
metrics = best_model.val(data="/content/dataset/data.yaml", split="test")
print("Test metrics:", metrics.results_dict)

# Download best.pt to your computer and place it at models/best.pt
files.download("/content/runs/onioncheck/weights/best.pt")
