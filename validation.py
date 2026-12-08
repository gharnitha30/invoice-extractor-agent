
from datetime import date, datetime


def validate_invoice(invoice):
    """
    Check whether an extracted invoice needs human review.
    """

    review_reasons = []

    # Rule 1: Total amount must not be missing
    if invoice.get("total_amount") is None:
        review_reasons.append("Total amount is missing")

    # Rule 2: Invoice date must not be in the future
    invoice_date = invoice.get("invoice_date")

    if invoice_date is None:
        review_reasons.append("Invoice date is missing")

    else:
        try:
            parsed_date = datetime.strptime(
                invoice_date, "%Y-%m-%d"
            ).date()

            if parsed_date > date.today():
                review_reasons.append("Invoice date is in the future")

        except ValueError:
            review_reasons.append("Invoice date is invalid")

    # Decide final status
    if review_reasons:
        status = "NEEDS_HUMAN_REVIEW"
    else:
        status = "PROCESSED"

    return {
        "status": status,
        "review_reasons": review_reasons
    }
