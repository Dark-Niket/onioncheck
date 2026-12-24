"""Dataset validation script for YOLO-formatted onion dataset (D1.10)."""

from pathlib import Path
import sys

CLASSES = {0: "healthy", 1: "rotten", 2: "sprouted", 3: "damaged", 4: "coin"}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}


def validate_dataset(data_dir: Path) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not data_dir.exists():
        return False, [f"Dataset folder not found: {data_dir}"]

    for split in ("train", "val", "test"):
        img_dir = data_dir / "images" / split
        lbl_dir = data_dir / "labels" / split
        if not img_dir.exists() or not lbl_dir.exists():
            errors.append(f"Missing split folders: {img_dir} and/or {lbl_dir}")
            continue

        images = [p for p in img_dir.iterdir() if p.suffix.lower() in IMAGE_EXTS]
        if not images:
            errors.append(f"No images found in {img_dir}")
            continue

        for img_path in images:
            lbl_path = lbl_dir / f"{img_path.stem}.txt"
            if not lbl_path.exists():
                errors.append(f"Missing label file: {lbl_path}")
                continue

            for line_no, raw in enumerate(lbl_path.read_text(encoding="utf-8").splitlines(), start=1):
                parts = raw.strip().split()
                if not parts:
                    continue
                if len(parts) != 5:
                    errors.append(f"{lbl_path}:{line_no} expected 5 columns, got {len(parts)}")
                    continue
                try:
                    cls_id = int(parts[0])
                    coords = [float(x) for x in parts[1:]]
                except ValueError:
                    errors.append(f"{lbl_path}:{line_no} non-numeric values")
                    continue
                if cls_id not in CLASSES:
                    errors.append(f"{lbl_path}:{line_no} unknown class id {cls_id}")
                if any(v < 0.0 or v > 1.0 for v in coords):
                    errors.append(f"{lbl_path}:{line_no} normalized box out of [0, 1] range")

    return len(errors) == 0, errors


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data")
    ok, issues = validate_dataset(target)
    if ok:
        print(f"Dataset OK: {target}")
        sys.exit(0)
    print(f"Dataset validation failed ({len(issues)} issues):")
    for issue in issues[:30]:
        print(" -", issue)
    sys.exit(1)
