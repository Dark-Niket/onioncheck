"""PDF report generator following docs/CONTRACT.md."""

from datetime import datetime
from io import BytesIO
from PIL import Image
from fpdf import FPDF

from src import detector


def make_report(image: Image.Image, result: dict, lot_no: str) -> bytes:
    """Generate a PDF grading report (bytes) for an already-annotated image."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Header
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 10, "OnionCheck - Batch Grading Report", ln=True)

    pdf.set_font("Helvetica", "", 10)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    clean_lot = (lot_no or "N/A").strip() or "N/A"
    pdf.cell(0, 6, f"Lot Number: {clean_lot}    |    Date: {now_str}", ln=True)

    if detector.IS_MOCK:
        pdf.ln(2)
        pdf.set_font("Helvetica", "B", 12)
        pdf.set_text_color(200, 30, 30)
        pdf.cell(0, 8, "DEMO DATA, not a real result (models/best.pt not loaded)", ln=True)
        pdf.set_text_color(0, 0, 0)

    pdf.ln(3)

    # Annotated image
    img_buf = BytesIO()
    image.convert("RGB").save(img_buf, format="JPEG", quality=85)
    img_buf.seek(0)
    pdf.image(img_buf, x=15, w=180)
    pdf.ln(4)

    # Summary metrics
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "Summary", ln=True)
    pdf.set_font("Helvetica", "", 10)

    urs_text = f"{result['urs_pct']}%" if result.get("size_measured") else "0.0% (not measured)"
    counts = result.get("counts", {})

    pdf.cell(0, 6, f"Total Onions: {result.get('total', 0)}", ln=True)
    pdf.cell(
        0,
        6,
        f"Grade A: {result.get('grade_a_pct', 0.0)}%   |   URS: {urs_text}   |   Rejected: {result.get('rejected_pct', 0.0)}%",
        ln=True,
    )
    pdf.cell(
        0,
        6,
        (
            f"Counts -> Healthy: {counts.get('healthy', 0)}, "
            f"Rotten: {counts.get('rotten', 0)}, "
            f"Sprouted: {counts.get('sprouted', 0)}, "
            f"Damaged: {counts.get('damaged', 0)}"
        ),
        ln=True,
    )

    # Item table
    items = result.get("items", [])
    if items:
        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 7, "Detected Items", ln=True)
        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(12, 7, "#", border=1)
        pdf.cell(28, 7, "Label", border=1)
        pdf.cell(24, 7, "Conf", border=1)
        pdf.cell(28, 7, "Size (mm)", border=1)
        pdf.cell(0, 7, "Reason", border=1, ln=True)

        pdf.set_font("Helvetica", "", 9)
        for idx, item in enumerate(items, start=1):
            size_val = f"{item['size_mm']}" if item.get("size_mm") is not None else "-"
            conf_val = f"{item.get('confidence', 0.0):.2f}"
            pdf.cell(12, 6, str(idx), border=1)
            pdf.cell(28, 6, str(item.get("label", "")), border=1)
            pdf.cell(24, 6, conf_val, border=1)
            pdf.cell(28, 6, size_val, border=1)
            pdf.cell(0, 6, str(item.get("reason", ""))[:48], border=1, ln=True)

    # Limits note
    pdf.ln(4)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(90, 90, 90)
    pdf.multi_cell(
        0,
        4,
        "Note: A top-down photo misses the underside and internal rot. "
        "Touching onions may be missed. Percentages are by onion count, not weight.",
    )
    pdf.set_text_color(0, 0, 0)

    return bytes(pdf.output())
