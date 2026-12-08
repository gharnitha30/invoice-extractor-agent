
from fastapi import FastAPI, UploadFile, File, HTTPException
from pathlib import Path
from uuid import uuid4
from PIL import Image
from pydantic import BaseModel 
from database import correct_and_resolve_invoice, get_all_invoices
from extractor import extract_text_from_pdf
from processor import process_invoice_text
from database import (
    create_tables,
    record_upload,
    update_upload_outcome
)
import io

app = FastAPI(
    title="Invoice Extractor Agent API",
    description="AI-powered vendor invoice processing API",
    version="1.0.0"
)

UPLOAD_FOLDER = Path("data/uploads")
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}


@app.on_event("startup")
def startup():
    create_tables()


@app.get("/")
def home():
    return {
        "message": "Invoice Extractor Agent API is running",
        "status": "ACTIVE"
    }
@app.get("/invoices")
def list_invoices():
    try:
        return get_all_invoices()
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not retrieve invoices: {str(error)}"
        )


@app.post("/upload")
async def upload_invoice(file: UploadFile = File(...)):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is missing"
        )

    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, PNG and JPG files are allowed"
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds 10 MB limit"
        )

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    if extension == ".pdf":
        if not content.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Invalid PDF file"
            )
    else:
        try:
            image = Image.open(io.BytesIO(content))
            image.verify()

            if image.format not in {"PNG", "JPEG"}:
                raise ValueError("Unsupported image format")

        except Exception:
            raise HTTPException(
                status_code=400,
                detail="Invalid or unsupported image file"
            )

    upload_id = str(uuid4())
    stored_filename = f"{upload_id}{extension}"
    file_path = UPLOAD_FOLDER / stored_filename

    file_path.write_bytes(content)

    try:
        record_upload(
            upload_id=upload_id,
            filename=file.filename,
            stored_path=str(file_path),
            content_type=file.content_type or "unknown",
            file_size=len(content)
        )

    except Exception:
        file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail="Upload could not be recorded"
        )

    try:
        # Extract text from PDF
        if extension == ".pdf":
            extracted_text = extract_text_from_pdf(str(file_path))

        else:
            raise ValueError(
                "Image OCR is not connected yet. Please upload a text-based PDF."
            )

        if not extracted_text.strip():
            raise ValueError(
                "No readable text found in PDF"
            )

        # Extract, validate and save invoice
        result = process_invoice_text(
            invoice_text=extracted_text,
            file_name=file.filename,
            upload_id=upload_id
        )

        return {
            "upload_id": upload_id,
            "filename": file.filename,
            "message": "Invoice processed successfully",
            "extracted_text": extracted_text,
            "invoice": result
        }

    except Exception as error:
        update_upload_outcome(
            upload_id,
            "PROCESSING_FAILED",
            str(error)
        )

        raise HTTPException(
            status_code=500,
            detail=f"Invoice processing failed: {str(error)}"
        )
    
class InvoiceCorrection(BaseModel):
    vendor_name: str
    invoice_date: str
    total_amount: float
    tax_amount: float


@app.put("/invoices/{invoice_id}/correct")
def correct_invoice(invoice_id: int, correction: InvoiceCorrection):
    try:
        result = correct_and_resolve_invoice(
            invoice_id=invoice_id,
            vendor_name=correction.vendor_name,
            invoice_date=correction.invoice_date,
            total_amount=correction.total_amount,
            tax_amount=correction.tax_amount
        )

        return {
            "message": "Invoice correction submitted",
            **result
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
