# Invoice Extractor Agent – Staff Guide

## 1. Purpose

This guide explains how accounting staff can use the Invoice Extractor Agent to upload invoices, review extracted information, correct errors, and complete invoice processing.

The system uses AI to extract invoice details and automated validation to identify invoices that need human attention.

## 2. How to Start the Application

1. Open the project folder in Visual Studio Code.
2. Open the terminal.
3. Start the FastAPI backend:

```bash
python -m uvicorn app.api:app --reload
```

4. Open another terminal.
5. Start the Streamlit dashboard:

```bash
streamlit run streamlit_app.py
```

6. Open the dashboard in your browser.

## 3. Uploading an Invoice

1. Open the Invoice Extractor dashboard.
2. Select a text-based PDF invoice using the upload option.
3. Submit the invoice.
4. Wait for the AI extraction process to finish.
5. Review the extracted vendor name, invoice date, total amount, and tax amount.
6. Check the processing status displayed by the application.

Always verify extracted information against the original invoice before using it for accounting purposes.

## 4. Understanding Processing Status

### PROCESSED

This status means the invoice passed the currently implemented validation checks.

Staff should still verify the extracted values against the original document.

### NEEDS_HUMAN_REVIEW

This status means the invoice requires manual attention.

The system currently flags these conditions:

- Total amount is missing.
- Invoice date is in the future.

The system records the reason for review so staff can understand what needs attention.

## 5. How to Handle Exceptions

### Case A: Total amount is missing

**What you may see:**
- The vendor name may be extracted.
- The invoice date may be available.
- The total amount is empty or null.
- Status is NEEDS_HUMAN_REVIEW.

**What staff should do:**

1. Open the original invoice.
2. Locate the final payable amount.
3. Enter the correct total amount in the correction form.
4. Verify the tax amount and other extracted details.
5. Submit the correction.
6. Confirm that the invoice status is updated.

### Case B: Invoice date is in the future

**What you may see:**
- The extracted invoice date is later than the current date.
- Status is NEEDS_HUMAN_REVIEW.

**What staff should do:**

1. Open the original invoice.
2. Check whether the date was extracted correctly.
3. If it is incorrect, enter the correct date.
4. Verify the other invoice fields.
5. Submit the correction.
6. Confirm the updated status.

If the future date is genuinely printed on the invoice, do not change it just to clear the warning. Follow the accounting firm's approval procedure.

## 6. Correcting an Invoice

1. Locate the invoice in the dashboard's review section.
2. Open its correction fields.
3. Compare each value with the original PDF.
4. Enter the verified vendor name, invoice date, total amount, and tax amount.
5. Submit the correction.
6. Check the updated status and review reasons.

An invoice should only be considered resolved when the information has been verified and the application no longer flags the implemented validation conditions.

## 7. When to Escalate

Contact the accounting supervisor when:

- The original invoice is unreadable.
- The amount or tax information is unclear.
- The invoice contains conflicting information.
- The invoice date appears unusual but cannot be verified.
- The correction cannot be completed.
- The application fails repeatedly.

Do not guess missing values or enter unverified financial information.

## 8. Important Safety and Accuracy Notes

- Always compare extracted information with the original invoice.
- Never assume AI-extracted information is automatically correct.
- Do not invent missing invoice values.
- Keep original invoice documents available for verification.
- Do not share API keys or confidential invoice information.
- Use the human-review process whenever information is incomplete or suspicious.

## 9. Current System Limitation

The current prototype supports text-based PDF invoices. Scanned image OCR is not connected yet.

If an invoice is scanned or image-only, use the firm's existing manual process until OCR support is added.

## 10. Final Staff Checklist

Before completing an invoice, confirm:

- [ ] Vendor name is correct.
- [ ] Invoice date is correct.
- [ ] Total amount is correct.
- [ ] Tax amount is correct.
- [ ] Any review warning has been investigated.
- [ ] Corrections have been submitted and verified.

**Remember:** AI assists the accounting team; staff remain responsible for verifying invoice information.
