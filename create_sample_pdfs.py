
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

SOURCE_FOLDER = Path("sample_invoices")
OUTPUT_FOLDER = Path("sample_invoices/pdf")
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

for text_file in sorted(SOURCE_FOLDER.glob("invoice_*.txt")):

    invoice_text = text_file.read_text(encoding="utf-8")

    pdf_path = OUTPUT_FOLDER / f"{text_file.stem}.pdf"

    pdf = canvas.Canvas(str(pdf_path), pagesize=A4)

    width, height = A4
    y = height - 60

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, y, "VENDOR INVOICE")

    y -= 40
    pdf.setFont("Helvetica", 11)

    for line in invoice_text.splitlines():

        if y < 60:
            pdf.showPage()
            pdf.setFont("Helvetica", 11)
            y = height - 60

        pdf.drawString(50, y, line[:100])
        y -= 20

    pdf.save()

    print(f"Created: {pdf_path}")

print("All five sample PDFs created!")
