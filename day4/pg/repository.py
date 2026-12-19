# methods for reading, writing, updating, and deleting invoices in the PostgreSQL invoices table
# read for single invoice, read for all invoices
from database import get_connection

# the table calls the vendor column "vendor"; the Invoice model calls it "vendor_name"
COLUMNS = "invoice_id, vendor, amount, status, approval"


# turn a database row into the same dict shape the JSON file used
def to_dict(row):
    invoice_id, vendor, amount, status, approval = row
    return {
        "invoice_id": invoice_id,
        "vendor_name": vendor,
        "amount": float(amount),
        "status": status,
        "approval": approval,
    }


# read all the invoices from the database
def read_invoices():
    with get_connection() as conn:
        rows = conn.execute(f"SELECT {COLUMNS} FROM invoices ORDER BY invoice_id").fetchall()
    return [to_dict(row) for row in rows]


# read a single invoice from the database
def read_invoice(invoice_id):
    with get_connection() as conn:
        row = conn.execute(
            f"SELECT {COLUMNS} FROM invoices WHERE invoice_id = %s", (invoice_id,)
        ).fetchone()
    return to_dict(row) if row else None


# write a new invoice to the database
def write_invoice(invoice):
    with get_connection() as conn:
        conn.execute(
            f"INSERT INTO invoices ({COLUMNS}) VALUES (%s, %s, %s, %s, %s)",
            (
                invoice["invoice_id"],
                invoice["vendor_name"],
                invoice["amount"],
                invoice["status"],
                invoice["approval"],
            ),
        )


# update an existing invoice in the database
def update_invoice(invoice_id, updated_invoice):
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE invoices
            SET vendor = %s, amount = %s, status = %s, approval = %s
            WHERE invoice_id = %s
            """,
            (
                updated_invoice["vendor_name"],
                updated_invoice["amount"],
                updated_invoice["status"],
                updated_invoice["approval"],
                invoice_id,
            ),
        )


# delete an existing invoice from the database
def delete_invoice(invoice_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM invoices WHERE invoice_id = %s", (invoice_id,))
