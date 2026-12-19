# Only business logic for creating a new invoice

import json
import re
from pathlib import Path

from models import Invoice, InvoiceCreate

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "address_invoice.json"
INVOICE_ID_PATTERN = re.compile(r"^INV-\d+$")


# raised when an invoice with the same id is already stored
class DuplicateInvoiceError(Exception):
    pass


# load all invoice records from the JSON data file
def load_invoices() -> list[dict]:
    with open(DATA_FILE, encoding="utf-8") as f:
        return json.load(f)


# write all invoice records back to the JSON data file
def save_invoices(invoices: list[dict]) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(invoices, f, indent=4)


# check the invoice id format and normalise it (trim spaces, upper case)
def validate_invoice_id(invoice_id: str) -> str:
    cleaned = invoice_id.strip().upper()
    if not INVOICE_ID_PATTERN.match(cleaned):
        raise ValueError(f"Invalid invoice_id '{invoice_id}'. Expected format INV-<number>, e.g. INV-111.")
    return cleaned


# business rules that pydantic field checks alone do not cover
def validate_new_invoice(invoice: InvoiceCreate) -> None:
    if not invoice.vendor_name.strip():
        raise ValueError("Vendor name must not be blank.")
    if invoice.status != "PENDING":
        raise ValueError(f"A new invoice must be created with status PENDING, not {invoice.status}.")


# validate the invoice, make sure it is not a duplicate, then save it
def create_invoice(invoice: InvoiceCreate) -> Invoice:
    invoice_id = validate_invoice_id(invoice.invoice_id)
    validate_new_invoice(invoice)

    invoices = load_invoices()
    if any(record.get("invoice_id") == invoice_id for record in invoices):
        raise DuplicateInvoiceError(f"Invoice {invoice_id} already exists.")

    new_invoice = Invoice(
        invoice_id=invoice_id,
        vendor_name=invoice.vendor_name.strip(),
        amount=invoice.amount,
        status=invoice.status,
        address=invoice.address,
    )

    # keep the same shape as the existing records in the data file (amount stored as a string)
    record = new_invoice.model_dump()
    record["amount"] = f"{new_invoice.amount:g}"
    invoices.append(record)
    save_invoices(invoices)

    return new_invoice
