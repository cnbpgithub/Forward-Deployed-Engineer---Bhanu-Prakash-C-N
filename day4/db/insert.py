import json
import os
from pathlib import Path

from dotenv import load_dotenv
import psycopg

# Load environment variables from .env file
load_dotenv()
database_url = os.getenv("DATABASE_URL")

json_file = Path(__file__).parent.parent / "data" / "invoices.json"

# The new invoice to insert
new_invoice = ("INV-115", "Emily", 45000.00, "PENDING", "MANAGER_REVIEW")
invoice_id, vendor, amount, status, approval = new_invoice


# 1. Insert into the database
try:
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO invoices (
                    invoice_id, vendor, amount,
                    status, approval
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                new_invoice,
            )

            # Confirm the insert worked by reading the record back
            cursor.execute("SELECT * FROM invoices WHERE invoice_id = %s", (invoice_id,))
            print("Inserted into database:", cursor.fetchone())
except psycopg.errors.UniqueViolation:
    # invoice_id is the primary key, so the same ID can't be inserted twice
    print(f"Invoice {invoice_id} already exists in the database.")


# 2. Add to invoices.json too, unless it is already there
invoices = json.loads(json_file.read_text())

if any(inv["invoice_id"] == invoice_id for inv in invoices):
    print(f"Invoice {invoice_id} already exists in invoices.json.")
else:
    # Same keys as the other records in the file (the file has no approval field)
    invoices.append(
        {"invoice_id": invoice_id, "vendor_name": vendor, "amount": amount, "status": status}
    )
    json_file.write_text(json.dumps(invoices, indent=4))
    print(f"Added {invoice_id} to invoices.json.")
