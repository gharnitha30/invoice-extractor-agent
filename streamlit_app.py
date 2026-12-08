
import streamlit as st
import pandas as pd
import requests
import json
import os

st.set_page_config(
    page_title="Invoice Extractor Agent",
    page_icon="📄",
    layout="wide"
)

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "https://invoice-extractor-agent-oregon.onrender.com"
).rstrip("/")

st.title("📄 Invoice Extractor Agent")
st.write("AI-powered vendor invoice processing dashboard")

# -------------------------
# Upload Invoice
# -------------------------

st.subheader("Upload a New Invoice")

uploaded_file = st.file_uploader(
    "Choose an invoice PDF",
    type=["pdf"]
)

if uploaded_file is not None:
    if st.button("Upload and Process Invoice"):
        try:
            files = {
                "file": (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    "application/pdf"
                )
            }

            with st.spinner("Processing invoice... Please wait."):
                response = requests.post(
                    f"{API_BASE_URL}/upload",
                    files=files,
                    timeout=180
                )

            if response.status_code == 200:
                result = response.json()
                st.success("Invoice processed successfully!")
                st.json(result)
                st.rerun()
            else:
                st.error(f"Upload failed: {response.text}")

        except requests.exceptions.RequestException as error:
            st.error(f"Could not connect to API: {error}")


# -------------------------
# Fetch Invoice Records
# -------------------------

st.divider()
st.subheader("Invoice Records")

if st.button("Refresh Records"):
    st.rerun()

try:
    with st.spinner("Loading invoice records..."):
        response = requests.get(
            f"{API_BASE_URL}/invoices",
            timeout=90
        )
        response.raise_for_status()
        invoices = response.json()

except requests.exceptions.RequestException as error:
    st.error(f"Could not load invoices: {error}")
    st.stop()

if not invoices:
    st.info("No invoices have been uploaded yet.")
    st.stop()

# Convert review reasons from JSON strings to lists
for invoice in invoices:
    reasons = invoice.get("review_reasons", [])

    if isinstance(reasons, str):
        try:
            invoice["review_reasons"] = json.loads(reasons)
        except (json.JSONDecodeError, TypeError):
            invoice["review_reasons"] = [reasons] if reasons else []

df = pd.DataFrame(invoices)

# -------------------------
# Dashboard Metrics
# -------------------------

total_invoices = len(df)
processed_count = (
    df["status"] == "PROCESSED"
).sum()
review_count = (
    df["status"] == "NEEDS_HUMAN_REVIEW"
).sum()

col1, col2, col3 = st.columns(3)

col1.metric("Total Invoices", total_invoices)
col2.metric("Processed", int(processed_count))
col3.metric("Needs Human Review", int(review_count))

# -------------------------
# Invoice Table
# -------------------------

st.divider()
st.subheader("All Invoices")

display_columns = [
    "id",
    "vendor_name",
    "invoice_date",
    "total_amount",
    "tax_amount",
    "file_name",
    "status"
]

available_columns = [
    column for column in display_columns
    if column in df.columns
]

st.dataframe(
    df[available_columns],
    use_container_width=True,
    hide_index=True,
    column_config={
        "id": "Invoice ID",
        "vendor_name": "Vendor",
        "invoice_date": "Invoice Date",
        "total_amount": st.column_config.NumberColumn(
            "Total Amount",
            format="₹%.2f"
        ),
        "tax_amount": st.column_config.NumberColumn(
            "Tax Amount",
            format="₹%.2f"
        ),
        "file_name": "File Name",
        "status": "Status"
    }
)


# -------------------------
# Human Review Section
# -------------------------

st.divider()
st.subheader("Invoices Requiring Human Review")

review_invoices = [
    invoice for invoice in invoices
    if invoice.get("status") == "NEEDS_HUMAN_REVIEW"
]

if not review_invoices:
    st.success("No invoices are waiting for human review.")

else:
    for invoice in review_invoices:

        invoice_id = invoice["id"]

        with st.expander(
            f"Invoice #{invoice_id} - "
            f"{invoice.get('vendor_name', 'Unknown Vendor')}"
        ):

            st.write("**File:**", invoice.get("file_name"))
            st.write("**Review Reasons:**")

            for reason in invoice.get("review_reasons", []):
                st.warning(reason)

            with st.form(key=f"correction_form_{invoice_id}"):

                vendor_name = st.text_input(
                    "Vendor Name",
                    value=invoice.get("vendor_name") or ""
                )

                invoice_date = st.text_input(
                    "Invoice Date (YYYY-MM-DD)",
                    value=invoice.get("invoice_date") or ""
                )

                total_amount = st.number_input(
                    "Corrected Total Amount",
                    min_value=0.0,
                    value=float(invoice.get("total_amount") or 0),
                    step=100.0
                )

                tax_amount = st.number_input(
                    "Corrected Tax Amount",
                    min_value=0.0,
                    value=float(invoice.get("tax_amount") or 0),
                    step=100.0
                )

                submitted = st.form_submit_button(
                    "Save Correction"
                )

                if submitted:

                    correction_data = {
                        "vendor_name": vendor_name,
                        "invoice_date": invoice_date,
                        "total_amount": total_amount,
                        "tax_amount": tax_amount
                    }

                    try:
                        correction_response = requests.put(
                            f"{API_BASE_URL}/invoices/{invoice_id}/correct",
                            json=correction_data,
                            timeout=60
                        )

                        if correction_response.status_code == 200:
                            st.success(
                                "Correction saved successfully!"
                            )
                            st.json(correction_response.json())
                            st.rerun()
                        else:
                            st.error(
                                f"Correction failed: "
                                f"{correction_response.text}"
                            )

                    except requests.exceptions.RequestException as error:
                        st.error(
                            f"Could not submit correction: {error}"
                        )

st.divider()
st.caption("Invoice Extractor Agent | Powered by FastAPI, Streamlit, SQLite and Gemini AI")
