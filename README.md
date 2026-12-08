# Invoice Extractor Agent

An AI-powered invoice processing prototype that extracts key information from PDF invoices, validates the extracted data, stores invoice records in an SQLite database, and flags exceptions for human review.

## 1. Problem Statement

Accounting staff often manually copy invoice details from PDF documents into accounting systems or spreadsheets. This process can be repetitive and may lead to data-entry errors.

This project demonstrates how AI-assisted extraction and automated validation can reduce manual work while keeping staff involved when an invoice needs attention.

## 2. Features

- Upload PDF invoices through a FastAPI endpoint.
- Extract invoice text using PyMuPDF.
- Use Google's Gemini model to extract invoice information.
- Return structured JSON containing:
  - Vendor name
  - Invoice date
  - Total amount
  - Tax amount
- Validate extracted invoice information.
- Flag invoices for human review when:
  - Total amount is missing.
  - Invoice date is in the future.
- Store invoice and upload records in SQLite.
- Display invoice records and review status in a Streamlit dashboard.
- Allow staff to correct invoice details and resolve review cases.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| AI extraction | Google Gemini |
| API | FastAPI |
| Dashboard | Streamlit |
| Database | SQLite |
| PDF text extraction | PyMuPDF |
| Data validation | Python |
| API testing | Swagger UI |
| Development environment | Visual Studio Code |

## 4. Project Structure

```text
invoice-extractor-agent/
├── app/
│   ├── __init__.py
│   └── api.py
├── data/
│   ├── invoices.db
│   └── uploads/
├── sample_invoices/
│   ├── invoice_01.txt
│   ├── invoice_02.txt
│   ├── invoice_03.txt
│   ├── invoice_04.txt
│   ├── invoice_05.txt
│   └── pdf/
├── database.py
├── extractor.py
├── processor.py
├── validation.py
├── streamlit_app.py
├── create_sample_pdfs.py
├── requirements.txt
├── .env
└── README.md
```

## 5. Setup Instructions

### Prerequisites

- Python 3.10 or above
- Google Gemini API key
- Visual Studio Code or another Python editor

### Install dependencies

```bash
pip install -r requirements.txt
```

### Configure the API key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Do not share or upload your API key.

### Start the FastAPI backend

```bash
python -m uvicorn app.api:app --reload
```

Open the API documentation:

http://127.0.0.1:8000/docs

### Start the Streamlit dashboard

Open another terminal and run:

```bash
streamlit run streamlit_app.py
```

## 6. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API home |
| POST | `/upload` | Upload and process an invoice |
| PUT | `/invoices/{invoice_id}/correct` | Correct invoice information |

The upload endpoint processes the invoice and returns the extracted information and processing outcome.

## 7. Validation and Exception Handling

The system checks the extracted invoice information before saving its processing outcome.

| Condition | Expected outcome |
|---|---|
| Total amount is missing | NEEDS_HUMAN_REVIEW |
| Invoice date is in the future | NEEDS_HUMAN_REVIEW |
| Required validation checks pass | PROCESSED |

Review reasons are stored so that accounting staff can understand why an invoice was flagged.

Staff can correct the extracted details and submit the corrected information through the review workflow.

## 8. Sample Invoice Results

The five official sample invoices produced the following results during testing:

| Vendor | Result |
|---|---|
| BluePeak Office Supplies Pvt. Ltd. | PROCESSED |
| SUNRISE ELECTRICALS | PROCESSED |
| Nova Cloud Services | PROCESSED |
| Metro Packaging Solutions | NEEDS_HUMAN_REVIEW |
| GreenLeaf Facility Services | NEEDS_HUMAN_REVIEW |

**Observed sample outcome:**
- Total sample invoices: 5
- Processed: 3
- Needs human review: 2
- Processed share: 60%
- Human-review share: 40%

These are results from a small demonstration dataset, not production accuracy measurements.

## 9. Pilot Plan

### Proposed pilot

Test the system with 100 invoices from an accounting workflow.

### Pilot metrics

**Extraction accuracy**

Number of correctly extracted required fields divided by the total number of required fields verified, multiplied by 100.

**Human-review share**

Number of invoices requiring human review divided by the total invoices processed, multiplied by 100.

### Proposed targets

| Metric | 30-day target |
|---|---|
| Extraction accuracy | Greater than 95% |
| Human-review share | Less than 5% |

These are proposed targets to be measured during the pilot, not achieved results.

### Baseline assumption

For planning purposes, assume that manual invoice entry takes approximately 5 minutes per invoice. This is an illustrative baseline and must be measured with the accounting team before the pilot.

## 10. Current Limitations

- The current working extraction path supports text-based PDF invoices.
- Image OCR for scanned invoices and image uploads is not connected yet.
- SQLite is used for this local prototype.
- The application has been tested locally and is not yet a production deployment.
- Duplicate invoice detection across different uploads is not implemented.

## 11. Engineering & AI Log

### Tools used

| Tool | Purpose |
|---|---|
| Python | Application development |
| Google Gemini | Invoice field extraction |
| FastAPI | Upload and correction API |
| Streamlit | Accounting staff dashboard |
| SQLite | Invoice and upload record storage |
| PyMuPDF | PDF text extraction |
| Swagger UI | API endpoint testing |
| Visual Studio Code | Development environment |
| ChatGPT | Assistance with code drafting, explanations, debugging, and documentation |

### AI-generated code and review

AI assistance was used to draft and review implementation snippets for invoice extraction, API integration, validation, and dashboard functionality.

The generated code was reviewed, adapted to the project structure, and tested during development. The extraction prompt was designed to request only the four required fields, use null for missing values, and return structured JSON.

### Rejected or corrected AI-assisted implementation

During implementation of the Gemini retry logic, an incorrectly indented code version caused a Python `SyntaxError: 'return' outside function`.

That version was discarded and the extractor file was rewritten with the retry logic correctly placed inside the extraction function. This debugging correction was verified by successfully starting the FastAPI server and completing a successful invoice upload test.

### Design decision

FastAPI was selected for the upload and correction endpoints, while Streamlit was used for the staff dashboard.

SQLite was selected instead of a larger database such as PostgreSQL because the project is a small local prototype and SQLite makes setup and testing simpler.

For a production deployment, a managed database and persistent file storage would be more suitable.

### Hardest bug encountered

The most difficult implementation issue was the indentation error in the Gemini retry logic.

**Observed failure:** `SyntaxError: 'return' outside function`.

**Correction:** Replaced the incorrectly structured implementation with a properly indented extractor function.

**Verification:** FastAPI started successfully, and a test PDF upload returned a successful HTTP response with extracted invoice information.

### Testing notes

The five official sample invoices were checked against the processing and review rules. An additional integration upload was also performed during development; its temporary duplicate test records were removed so the official demonstration dataset contains five invoices.

## 12. Future Improvements

- Add OCR support for scanned PDF and image invoices.
- Improve duplicate invoice detection.
- Add authentication and role-based access.
- Integrate with accounting software such as Tally.
- Use persistent cloud storage and a production database.
- Deploy the application for wider pilot testing.

## 13. Conclusion

The Invoice Extractor Agent demonstrates an AI-assisted invoice processing workflow that extracts important invoice information, validates it, stores it in a database, and sends exceptions to human staff for review.

The prototype aims to reduce repetitive manual data entry while maintaining human oversight for incomplete or unusual invoices.
