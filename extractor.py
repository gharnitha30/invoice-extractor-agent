
import json
import time
import pymupdf
from dotenv import load_dotenv
from google import genai

load_dotenv()


def extract_text_from_pdf(file_path):
    document = pymupdf.open(file_path)
    extracted_text = ""

    for page in document:
        extracted_text += page.get_text()

    document.close()
    return extracted_text


def extract_invoice_fields(invoice_text):

    if not invoice_text or not invoice_text.strip():
        raise ValueError("Invoice text is empty")

    client = genai.Client()

    prompt = f"""
    You are an invoice data extraction assistant.

    Extract these four fields:
    vendor_name, invoice_date, total_amount, tax_amount.

    Do not invent or guess missing information.
    Missing fields must be null.
    Date format must be YYYY-MM-DD.
    Amounts must be numeric without currency symbols or commas.
    Use final payable total, not subtotal.

    Return only valid JSON with exactly four keys.

    Invoice text:
    {invoice_text}
    """

    response = None

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config={"response_mime_type": "application/json"}
            )
            break

        except Exception as error:
            error_message = str(error)

            if "503" in error_message or "UNAVAILABLE" in error_message:

                if attempt == 2:
                    raise RuntimeError(
                        "Gemini is temporarily unavailable. "
                        "Please try again later."
                    )

                wait_time = 2 ** (attempt + 1)

                print(
                    f"Gemini unavailable. Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)

            else:
                raise

    result = json.loads(response.text)

    fields = {
        "vendor_name": result.get("vendor_name"),
        "invoice_date": result.get("invoice_date"),
        "total_amount": result.get("total_amount"),
        "tax_amount": result.get("tax_amount")
    }

    for field in ["total_amount", "tax_amount"]:

        value = fields[field]

        if value is not None:

            if isinstance(value, str):
                value = (
                    value.replace(",", "")
                    .replace("₹", "")
                    .replace("Rs.", "")
                    .strip()
                )

            fields[field] = float(value)

    return fields
