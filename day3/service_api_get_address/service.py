# Only business logic for looking up an invoice's address

import json
import re
from pathlib import Path

from models import Address, InvoiceAddress

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "address_invoice.json"
INVOICE_ID_PATTERN = re.compile(r"^INV-\d+$")


# load all invoice records from the JSON data file
def load_invoices() -> list[dict]:
    with open(DATA_FILE, encoding="utf-8") as f:
        return json.load(f)


# check the invoice id format and normalise it (trim spaces, upper case)
def validate_invoice_id(invoice_id: str) -> str:
    cleaned = invoice_id.strip().upper()
    if not INVOICE_ID_PATTERN.match(cleaned):
        raise ValueError(f"Invalid invoice_id '{invoice_id}'. Expected format INV-<number>, e.g. INV-101.")
    return cleaned


# find the invoice and return its address, validated through the pydantic models
def get_address_by_invoice_id(invoice_id: str) -> InvoiceAddress:
    invoice_id = validate_invoice_id(invoice_id)

    for record in load_invoices():
        if record.get("invoice_id") == invoice_id:
            if not record.get("address"):
                raise LookupError(f"Invoice {invoice_id} has no address on file.")
            return InvoiceAddress(
                invoice_id=record["invoice_id"],
                vendor_name=record.get("vendor_name", ""),
                address=Address(**record["address"]),
            )

    raise LookupError(f"Invoice {invoice_id} not found.")
