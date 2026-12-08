
from extractor import extract_invoice_fields
from validation import validate_invoice
from database import save_invoice


def process_invoice_text(invoice_text, file_name, upload_id):
    """
    Extract, validate and save one invoice.
    """

    # Step 1: Extract fields using Gemini AI
    invoice = extract_invoice_fields(invoice_text)

    # Step 2: Validate the extracted information
    validation = validate_invoice(invoice)

    status = validation["status"]
    review_reasons = validation["review_reasons"]

    # Step 3: Save the invoice in SQLite
    invoice_id = save_invoice(
        invoice=invoice,
        file_name=file_name,
        status=status,
        review_reasons=review_reasons,
        upload_id=upload_id
    )

    return {
        "invoice_id": invoice_id,
        "file_name": file_name,
        "vendor_name": invoice["vendor_name"],
        "invoice_date": invoice["invoice_date"],
        "total_amount": invoice["total_amount"],
        "tax_amount": invoice["tax_amount"],
        "status": status,
        "review_reasons": review_reasons
    }
