from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

REPORTS_DIR = Path("reports")
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def generate_pdf_report(dataset_name: str, quality: dict, models: list[dict], anomaly: dict | None) -> str:
    safe = "".join(c if c.isalnum() else "_" for c in dataset_name.lower())
    out_path = REPORTS_DIR / f"{safe}_report.pdf"
    c = canvas.Canvas(str(out_path), pagesize=letter)
    y = 750

    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, f"InsightIQ AI Report: {dataset_name}")
    y -= 30

    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, f"Data Quality Score: {quality.get('quality_score', 'N/A')} / 100")
    y -= 20

    ov = quality.get("overview", {})
    c.setFont("Helvetica", 10)
    c.drawString(50, y, f"Rows: {ov.get('total_rows')} | Columns: {ov.get('total_columns')} | Missing: {ov.get('missing_percentage')}% | Duplicates: {ov.get('duplicate_rows')}")
    y -= 28

    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Trained ML Models")
    y -= 18
    c.setFont("Helvetica", 10)
    for m in models[:6]:
        c.drawString(60, y, f"- {m['algorithm']} ({m['problem_type']}): {m['metrics']}")
        y -= 16

    y -= 16
    if anomaly:
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, f"Anomaly Detection: {anomaly['anomaly_count']} anomalies ({anomaly['anomaly_percentage']}%)")

    c.save()
    return str(out_path)