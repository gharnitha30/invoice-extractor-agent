from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
)

OUTPUT = "PILOT_PACK.pdf"

doc = SimpleDocTemplate(
    OUTPUT,
    pagesize=A4,
    rightMargin=17*mm,
    leftMargin=17*mm,
    topMargin=15*mm,
    bottomMargin=15*mm
)

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="MainTitle", parent=styles["Title"],
    fontSize=21, leading=25, alignment=TA_CENTER,
    textColor=colors.HexColor("#17365D"), spaceAfter=8
))
styles.add(ParagraphStyle(
    name="Section", parent=styles["Heading2"],
    fontSize=13, leading=16, textColor=colors.HexColor("#17365D"),
    spaceBefore=8, spaceAfter=5
))
styles.add(ParagraphStyle(
    name="BodySmall", parent=styles["BodyText"],
    fontSize=9, leading=12, spaceAfter=4
))
styles.add(ParagraphStyle(
    name="SubTitle", parent=styles["Normal"],
    fontSize=10, leading=14, alignment=TA_CENTER,
    textColor=colors.HexColor("#555555"), spaceAfter=12
))

story = []

# PAGE 1
story.append(Paragraph("INVOICE EXTRACTOR AGENT", styles["MainTitle"]))
story.append(Paragraph(
    "Pilot Pack | AI-assisted invoice processing prototype",
    styles["SubTitle"]
))

story.append(Paragraph("1. Workflow: Before and After", styles["Section"]))

workflow_data = [
    [
        Paragraph("<b>BEFORE: Manual workflow</b>", styles["BodySmall"]),
        Paragraph("<b>AFTER: Assisted workflow</b>", styles["BodySmall"])
    ],
    [
        Paragraph(
            "1. Staff open each invoice.<br/>"
            "2. Manually read invoice details.<br/>"
            "3. Copy values into a spreadsheet or accounting system.<br/>"
            "4. Check missing or unusual information manually.",
            styles["BodySmall"]
        ),
        Paragraph(
            "1. Staff upload a text-based PDF.<br/>"
            "2. Gemini extracts four invoice fields.<br/>"
            "3. Validation checks the extracted information.<br/>"
            "4. Results are stored in SQLite.<br/>"
            "5. Exceptions are sent to staff for correction.",
            styles["BodySmall"]
        )
    ]
]

t = Table(workflow_data, colWidths=[85*mm, 85*mm])
t.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#DCE6F1")),
    ("BACKGROUND", (1, 0), (1, 0), colors.HexColor("#D9EAD3")),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ("TOPPADDING", (0, 0), (-1, -1), 8),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
]))
story.append(t)

story.append(Paragraph("2. Current Demonstration Results", styles["Section"]))
story.append(Paragraph(
    "The five official sample invoices produced the following observed results:",
    styles["BodySmall"]
))

results = [
    ["Measure", "Observed result"],
    ["Total sample invoices", "5"],
    ["Processed", "3 (60%)"],
    ["Needs human review", "2 (40%)"],
    ["Review conditions demonstrated", "Future invoice date; missing total amount"]
]
t = Table(results, colWidths=[85*mm, 85*mm])
t.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("FONTSIZE", (0, 0), (-1, -1), 9),
    ("PADDING", (0, 0), (-1, -1), 6),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
]))
story.append(t)
story.append(Spacer(1, 5))
story.append(Paragraph(
    "<b>Important:</b> These are workflow outcomes from five demonstration "
    "invoices. They are not a measurement of extraction accuracy or a "
    "production performance claim.",
    styles["BodySmall"]
))

story.append(Paragraph("3. Proposed 100-Invoice Pilot", styles["Section"]))
pilot = [
    ["Pilot element", "Plan"],
    ["Pilot size", "100 invoices from an accounting workflow"],
    ["Extraction accuracy", "Correct required fields / total required fields verified × 100"],
    ["Human-review share", "Invoices sent for review / total invoices × 100"],
    ["30-day accuracy target", "Greater than 95%"],
    ["30-day review target", "Less than 5%"],
    ["Baseline assumption", "5 minutes of manual entry per invoice; illustrative only"]
]
t = Table(pilot, colWidths=[55*mm, 115*mm])
t.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("FONTSIZE", (0, 0), (-1, -1), 8.5),
    ("PADDING", (0, 0), (-1, -1), 5),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
]))
story.append(t)
story.append(Spacer(1, 5))
story.append(Paragraph(
    "The manual-time baseline must be measured with the accounting team. "
    "Pilot targets are proposed goals, not achieved results.",
    styles["BodySmall"]
))

story.append(PageBreak())

# PAGE 2
story.append(Paragraph("FRONTLINE STAFF GUIDE", styles["MainTitle"]))
story.append(Paragraph(
    "How to review, correct and escalate invoice exceptions",
    styles["SubTitle"]
))

story.append(Paragraph("1. Normal Invoice Processing", styles["Section"]))
story.append(Paragraph(
    "1. Start the API and Streamlit dashboard.<br/>"
    "2. Upload a text-based PDF invoice.<br/>"
    "3. Check the extracted vendor name, invoice date, total amount and tax amount.<br/>"
    "4. Compare the extracted values with the original invoice.<br/>"
    "5. Confirm the displayed processing status.",
    styles["BodySmall"]
))

story.append(Paragraph("2. Understand the Status", styles["Section"]))
status_data = [
    ["Status", "Meaning", "Staff action"],
    ["PROCESSED", "Implemented validation checks passed.", "Verify values against the original invoice."],
    ["NEEDS_HUMAN_REVIEW", "A validation exception was detected.", "Read the reason and investigate the original invoice."]
]
t = Table(status_data, colWidths=[42*mm, 63*mm, 65*mm])
t.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("FONTSIZE", (0, 0), (-1, -1), 8),
    ("PADDING", (0, 0), (-1, -1), 5),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
]))
story.append(t)

story.append(Paragraph("3. Exception Handling", styles["Section"]))
exceptions = [
    ["Exception", "What staff should do"],
    [
        "Missing total amount",
        "Open the original invoice. Locate the final payable amount. "
        "Enter the verified total and check the tax amount before submitting."
    ],
    [
        "Future invoice date",
        "Compare the extracted date with the original. Correct it only if "
        "the extraction is wrong. If the date is genuinely in the future, "
        "follow the accounting firm's approval procedure."
    ]
]
t = Table(exceptions, colWidths=[48*mm, 122*mm])
t.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE6F1")),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("FONTSIZE", (0, 0), (-1, -1), 8.5),
    ("PADDING", (0, 0), (-1, -1), 6),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
]))
story.append(t)

story.append(Paragraph("4. Correction and Resolution", styles["Section"]))
story.append(Paragraph(
    "1. Find the invoice in the review section.<br/>"
    "2. Compare all four fields with the original PDF.<br/>"
    "3. Enter verified corrections in the correction form.<br/>"
    "4. Submit the correction.<br/>"
    "5. Confirm that the updated status and review reasons are correct.",
    styles["BodySmall"]
))

story.append(Paragraph("5. When to Escalate", styles["Section"]))
story.append(Paragraph(
    "Contact the accounting supervisor if the invoice is unreadable, "
    "amounts or tax details conflict, a date cannot be verified, or the "
    "application repeatedly fails. Never guess missing financial values.",
    styles["BodySmall"]
))

story.append(Paragraph("6. Staff Verification Checklist", styles["Section"]))
story.append(Paragraph(
    "[ ] Vendor name verified<br/>"
    "[ ] Invoice date verified<br/>"
    "[ ] Total amount verified<br/>"
    "[ ] Tax amount verified<br/>"
    "[ ] Review warning investigated<br/>"
    "[ ] Correction submitted and checked, if needed",
    styles["BodySmall"]
))

story.append(Spacer(1, 8))
story.append(Paragraph(
    "<b>Current limitation:</b> This prototype supports text-based PDFs. "
    "Scanned-image OCR is not connected. Use the firm's existing manual "
    "process for image-only invoices. Staff remain responsible for "
    "verifying all extracted financial information.",
    styles["BodySmall"]
))

doc.build(story)
print(f"Created {OUTPUT}")
