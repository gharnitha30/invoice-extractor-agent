

import streamlit as st
import pandas as pd
import requests 

from database import get_all_invoices, correct_and_resolve_invoice

st.set_page_config(
    page_title="Invoice Extractor Agent",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Invoice Extractor Agent")
st.write("AI-powered vendor invoice processing dashboard")

# Invoice Upload Section
st.subheader("Upload a New Invoice")

uploaded_file = st.file_uploader(
    "Choose an invoice PDF or image",
    type=["pdf", "png", "jpg", "jpeg"]
)

if uploaded_file is not None:

    if st.button("Upload and Process Invoice"):

        try:
            files = {
                "file": (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    uploaded_file.type
                )
            }

            response = requests.post(
                "http://127.0.0.1:8000/upload",
                files=files,
                timeout=120
            )

            if response.status_code == 200:
                st.success("Invoice uploaded and processed successfully!")
                st.json(response.json())
                st.rerun()

            else:
                st.error(f"Upload failed: {response.text}")

        except requests.exceptions.RequestException as error:
            st.error(f"Could not connect to the API: {error}")


# Load invoice records
invoices = get_all_invoices()

if not invoices:
    st.info("No invoices have been uploaded yet.")
    st.stop()

# Convert database records into a DataFrame
df = pd.DataFrame(invoices)

# Dashboard metrics
total_invoices = len(df)
processed = len(df[df["status"] == "PROCESSED"])
needs_review = len(df[df["status"] == "NEEDS_HUMAN_REVIEW"])

col1, col2, col3 = st.columns(3)

col1.metric("Total Invoices", total_invoices)
col2.metric("Processed", processed)
col3.metric("Needs Human Review", needs_review)

st.divider()

# Invoice table
st.subheader("All Invoices")

st.dataframe(
    df[
        [
            "id",
            "vendor_name",
            "invoice_date",
            "total_amount",
            "tax_amount",
            "file_name",
            "status"
        ]
    ],
    use_container_width=True,
    hide_index=True
)

st.divider()

# Human review section
st.subheader("Invoices Requiring Human Review")

review_df = df[df["status"] == "NEEDS_HUMAN_REVIEW"]

if review_df.empty:
    st.success("No invoices currently require review.")

else:
    for _, invoice in review_df.iterrows():

        with st.expander(
            f"Invoice #{invoice['id']} - {invoice['vendor_name']}"
        ):

            st.write("Review reason:", invoice["review_reasons"])

            with st.form(f"correction_form_{invoice['id']}"):

                vendor_name = st.text_input(
                    "Vendor Name",
                    value=invoice["vendor_name"] or ""
                )

                invoice_date = st.text_input(
                    "Invoice Date (YYYY-MM-DD)",
                    value=invoice["invoice_date"] or ""
                )

                total_missing = st.checkbox(
                    "Total amount is missing",
                    value=pd.isna(invoice["total_amount"])
                )

                if total_missing:
                    total_amount = None
                else:
                    total_amount = st.number_input(
                        "Total Amount",
                        min_value=0.0,
                        value=float(
                            invoice["total_amount"]
                            if pd.notna(invoice["total_amount"])
                            else 0.0
                        )
                    )

                tax_amount = st.number_input(
                    "Tax Amount",
                    min_value=0.0,
                    value=float(
                        invoice["tax_amount"]
                        if pd.notna(invoice["tax_amount"])
                        else 0.0
                    )
                )

                submitted = st.form_submit_button(
                    "Save Correction"
                )

                if submitted:
                    try:
                        result = correct_and_resolve_invoice(
                            invoice_id=int(invoice["id"]),
                            vendor_name=vendor_name,
                            invoice_date=invoice_date,
                            total_amount=total_amount,
                            tax_amount=tax_amount
                        )

                        st.success(
                            f"Invoice updated! Status: {result['status']}"
                        )

                        st.rerun()

                    except Exception as error:
                        st.error(f"Correction failed: {error}")
