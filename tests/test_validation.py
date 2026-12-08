import unittest
from validation import validate_invoice


class TestInvoiceValidation(unittest.TestCase):

    def test_valid_invoice(self):
        invoice = {
            "total_amount": 11800,
            "invoice_date": "2026-12-01"
        }
        result = validate_invoice(invoice)
        self.assertEqual(result["status"], "PROCESSED")
        self.assertEqual(result["review_reasons"], [])

    def test_missing_total(self):
        invoice = {
            "total_amount": None,
            "invoice_date": "2026-12-01"
        }
        result = validate_invoice(invoice)
        self.assertEqual(result["status"], "NEEDS_HUMAN_REVIEW")
        self.assertIn("Total amount is missing", result["review_reasons"])

    def test_future_invoice_date(self):
        invoice = {
            "total_amount": 5000,
            "invoice_date": "2099-01-01"
        }
        result = validate_invoice(invoice)
        self.assertEqual(result["status"], "NEEDS_HUMAN_REVIEW")
        self.assertIn("Invoice date is in the future", result["review_reasons"])

    def test_missing_invoice_date(self):
        invoice = {
            "total_amount": 5000,
            "invoice_date": None
        }
        result = validate_invoice(invoice)
        self.assertEqual(result["status"], "NEEDS_HUMAN_REVIEW")
        self.assertIn("Invoice date is missing", result["review_reasons"])

    def test_invalid_invoice_date(self):
        invoice = {
            "total_amount": 5000,
            "invoice_date": "invalid-date"
        }
        result = validate_invoice(invoice)
        self.assertEqual(result["status"], "NEEDS_HUMAN_REVIEW")
        self.assertIn("Invoice date is invalid", result["review_reasons"])


if __name__ == "__main__":
    unittest.main()
