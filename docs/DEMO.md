# OnionCheck 3-Minute Demo Script (SIH26031)

## 0:00 - 0:30 | Problem & Solution
- Procurement centres grade onion lots manually, leading to subjective rejections and farmer disputes.
- OnionCheck takes one photo of spread-out onions and produces objective counts, Grade A / URS / Rejected percentages, annotated boxes with reasons, and a downloadable PDF lot report.

## 0:30 - 1:30 | Live App Walkthrough
1. Open the Flutter app (Android or Web).
2. Enter a **Lot Number** (e.g., `LOT-NASIK-104`) and optional **Coin Diameter (mm)** (e.g., `27`).
3. Capture or upload a photo of spread-out onions.
4. Show the annotated image with color-coded boxes and rejection reasons (`rotten`, `sprouted`, `damaged`, `undersized`).
5. Point out the summary cards (`Total`, `Grade A %`, `URS %`, `Rejected %`) and the per-onion breakdown table.

## 1:30 - 2:15 | Stretch Features & Honesty
- Tap **Add Turned-Onions Photo** to inspect the other side of the batch side-by-side.
- Highlight the built-in limits disclaimer: top-down photos miss underside/internal rot and touching onions.
- If `models/best.pt` is not loaded, the app clearly displays **"DEMO DATA, not a real result"** on screen and in the PDF.

## 2:15 - 3:00 | PDF Report & Free Stack
- Tap **Download / Share PDF** to generate and open the official lot report with date, lot number, annotated photo, and counts.
- Mention the 100% free architecture: Flutter frontend, FastAPI + YOLOv8n backend on Hugging Face Spaces (16 GB RAM free), trained on Google Colab free T4 GPU.
