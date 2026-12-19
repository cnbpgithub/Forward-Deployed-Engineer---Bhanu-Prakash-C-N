import json
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()
database_url = os.getenv("DATABASE_URL")

json_file = Path(__file__).parent.parent / "data" / "invoices.json"
invoices = json.loads(json_file.read_text())


# Approval rules (same as day3 service.py), checked in this order
def determine_approval(vendor, amount):
    if not vendor:
        return "INVALID"
    if amount > 100000:
        return "FINANCE_REVIEW"
    if amount >= 25000:
        return "MANAGER_REVIEW"
    return "STANDARD"


inserted, duplicates, skipped = 0, 0, 0

with psycopg.connect(database_url) as conn:
    with conn.cursor() as cursor:
        for inv in invoices:
            # Skip rows without a valid amount (the table needs amount > 0)
            try:
                amount = float(inv["amount"])
            except (TypeError, ValueError):
                amount = 0
            if amount <= 0:
                print(f"Skipped {inv['invoice_id']}: invalid amount {inv['amount']!r}")
                skipped += 1
                continue

            cursor.execute(
                """
                INSERT INTO invoices (invoice_id, vendor, amount, status, approval)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (invoice_id) DO NOTHING
                """,
                (
                    inv["invoice_id"],
                    inv["vendor_name"],
                    amount,
                    inv["status"] or "PENDING",
                    determine_approval(inv["vendor_name"], amount),
                ),
            )
            if cursor.rowcount == 1:
                inserted += 1
            else:
                duplicates += 1

print(f"Inserted: {inserted}, duplicates ignored: {duplicates}, skipped: {skipped}")
