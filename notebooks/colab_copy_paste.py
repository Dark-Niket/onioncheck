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


# --- CELL 3: Create / verify data.yaml ---
# Adjust paths below only if your zip puts train/val/test in a subfolder.
data_yaml = """
path: /content/dataset
train: images/train
val: images/val
test: images/test
names:
  0: healthy
  1: rotten
  2: sprouted
  3: damaged
  4: coin
""".strip()

with open("/content/dataset/data.yaml", "w") as f:
    f.write(data_yaml)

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
