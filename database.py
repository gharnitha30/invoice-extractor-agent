
import sqlite3
import json
from pathlib import Path

DATABASE_NAME = Path("data/invoices.db")


def get_connection():
    DATABASE_NAME.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DATABASE_NAME)


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # Main invoice table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_number TEXT,
            invoice_date TEXT,
            vendor_name TEXT,
            customer_name TEXT,
            subtotal REAL,
            tax_amount REAL,
            total_amount REAL,
            due_date TEXT,
            file_name TEXT,
            status TEXT DEFAULT 'PROCESSED',
            review_reasons TEXT DEFAULT '[]',
            upload_id TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Invoice items table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoice_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_id INTEGER,
            description TEXT,
            quantity REAL,
            unit_price REAL,
            amount REAL,
            FOREIGN KEY (invoice_id) REFERENCES invoices(id)
        )
    """)

    # Uploaded files table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS uploads (
            upload_id TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            stored_path TEXT NOT NULL,
            content_type TEXT,
            file_size INTEGER,
            status TEXT DEFAULT 'RECEIVED',
            final_outcome TEXT,
            outcome_reason TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Upgrade an existing invoices table without deleting its data
    cursor.execute("PRAGMA table_info(invoices)")
    existing_columns = [
        column[1] for column in cursor.fetchall()
    ]

    if "status" not in existing_columns:
        cursor.execute("""
            ALTER TABLE invoices
            ADD COLUMN status TEXT DEFAULT 'PROCESSED'
        """)

    if "review_reasons" not in existing_columns:
        cursor.execute("""
            ALTER TABLE invoices
            ADD COLUMN review_reasons TEXT DEFAULT '[]'
        """)

    if "upload_id" not in existing_columns:
        cursor.execute("""
            ALTER TABLE invoices
            ADD COLUMN upload_id TEXT
        """)

    # Prevent saving multiple invoice records for one upload
    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        unique_invoice_upload
        ON invoices(upload_id)
        WHERE upload_id IS NOT NULL
    """)

    conn.commit()
    conn.close()


def record_upload(
    upload_id,
    filename,
    stored_path,
    content_type,
    file_size
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO uploads (
            upload_id, filename, stored_path,
            content_type, file_size, status
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        upload_id,
        filename,
        stored_path,
        content_type,
        file_size,
        "RECEIVED"
    ))

    conn.commit()
    conn.close()


def get_all_uploads():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM uploads
        ORDER BY created_at DESC
    """)

    records = cursor.fetchall()
    columns = [column[0] for column in cursor.description]

    conn.close()

    return [dict(zip(columns, row)) for row in records]


def save_invoice(
    invoice,
    file_name,
    status="PROCESSED",
    review_reasons=None,
    upload_id=None
):
    conn = get_connection()
    cursor = conn.cursor()

    if review_reasons is None:
        review_reasons = []

    reasons_json = json.dumps(review_reasons)
    outcome_reason = "; ".join(review_reasons)

    try:
        cursor.execute("""
            INSERT INTO invoices (
                invoice_number,
                invoice_date,
                vendor_name,
                customer_name,
                subtotal,
                tax_amount,
                total_amount,
                due_date,
                file_name,
                status,
                review_reasons,
                upload_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            invoice.get("invoice_number"),
            invoice.get("invoice_date"),
            invoice.get("vendor_name"),
            invoice.get("customer_name"),
            invoice.get("subtotal"),
            invoice.get("tax_amount"),
            invoice.get("total_amount"),
            invoice.get("due_date"),
            file_name,
            status,
            reasons_json,
            upload_id
        ))

        invoice_id = cursor.lastrowid

        # Save individual invoice items, if available
        for item in invoice.get("items", []):
            cursor.execute("""
                INSERT INTO invoice_items (
                    invoice_id, description,
                    quantity, unit_price, amount
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                invoice_id,
                item.get("description"),
                item.get("quantity"),
                item.get("unit_price"),
                item.get("amount")
            ))

        # Update the uploaded file with its final outcome
        if upload_id:
            cursor.execute("""
                UPDATE uploads
                SET status = ?,
                    final_outcome = ?,
                    outcome_reason = ?
                WHERE upload_id = ?
            """, (
                status,
                status,
                outcome_reason,
                upload_id
            ))

            if cursor.rowcount == 0:
                raise ValueError(
                    "Upload ID not found in uploads table"
                )

        conn.commit()
        return invoice_id

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def get_all_invoices():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM invoices
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    columns = [column[0] for column in cursor.description]

    conn.close()

    return [dict(zip(columns, row)) for row in records]

def update_upload_outcome(upload_id, status, reason):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE uploads
        SET status = ?,
            final_outcome = ?,
            outcome_reason = ?
        WHERE upload_id = ?
    """, (status, status, reason, upload_id))

    conn.commit()
    conn.close()
def correct_and_resolve_invoice(
    invoice_id,
    vendor_name,
    invoice_date,
    total_amount,
    tax_amount
):
    from validation import validate_invoice

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT upload_id
            FROM invoices
            WHERE id = ?
        """, (invoice_id,))

        record = cursor.fetchone()

        if record is None:
            raise ValueError("Invoice not found")

        upload_id = record[0]

        corrected_invoice = {
            "vendor_name": vendor_name.strip() if vendor_name else None,
            "invoice_date": invoice_date,
            "total_amount": float(total_amount) if total_amount is not None else None,
            "tax_amount": float(tax_amount) if tax_amount is not None else None
        }

        if not corrected_invoice["vendor_name"]:
            raise ValueError("Vendor name is required")

        validation = validate_invoice(corrected_invoice)
        status = validation["status"]
        reasons = validation["review_reasons"]

        cursor.execute("""
            UPDATE invoices
            SET vendor_name = ?,
                invoice_date = ?,
                total_amount = ?,
                tax_amount = ?,
                status = ?,
                review_reasons = ?
            WHERE id = ?
        """, (
            corrected_invoice["vendor_name"],
            corrected_invoice["invoice_date"],
            corrected_invoice["total_amount"],
            corrected_invoice["tax_amount"],
            status,
            json.dumps(reasons),
            invoice_id
        ))

        if upload_id:
            cursor.execute("""
                UPDATE uploads
                SET status = ?,
                    final_outcome = ?,
                    outcome_reason = ?
                WHERE upload_id = ?
            """, (
                status,
                status,
                "; ".join(reasons),
                upload_id
            ))

        conn.commit()

        return {
            "invoice_id": invoice_id,
            "status": status,
            "review_reasons": reasons
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

