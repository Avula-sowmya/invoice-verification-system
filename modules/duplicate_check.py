
import sqlite3
from pathlib import Path

DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "database"
    / "invoices.db"
)


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vendor TEXT NOT NULL,
                invoice_number TEXT NOT NULL,
                vendor_key TEXT NOT NULL,
                invoice_key TEXT NOT NULL,
                invoice_date TEXT,
                grand_total TEXT,
                status TEXT DEFAULT 'RECEIVED',
                UNIQUE(vendor_key, invoice_key)
            )
        """)


def check_duplicate(vendor, invoice_number):
    initialize_database()

    with get_connection() as conn:
        result = conn.execute("""
            SELECT id
            FROM invoices
            WHERE vendor_key = ?
            AND invoice_key = ?
        """, (
            vendor.strip().lower(),
            invoice_number.strip().upper()
        )).fetchone()

    return result is not None


def save_invoice(invoice_data):
    initialize_database()

    try:
        with get_connection() as conn:
            conn.execute("""
                INSERT INTO invoices (
                    vendor,
                    invoice_number,
                    vendor_key,
                    invoice_key,
                    invoice_date,
                    grand_total
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                invoice_data["vendor"],
                invoice_data["invoice_number"],
                invoice_data["vendor"].strip().lower(),
                invoice_data["invoice_number"].strip().upper(),
                invoice_data.get("invoice_date"),
                invoice_data.get("grand_total")
            ))

        return True

    except sqlite3.IntegrityError:
        return False
