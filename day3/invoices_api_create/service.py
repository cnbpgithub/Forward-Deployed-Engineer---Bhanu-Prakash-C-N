# The chef: only business rules. No file access, no FastAPI here.

# raised when an invoice with the same id is already stored
class DuplicateInvoiceError(Exception):
    pass

# Rules are checked in this order:
#   1. no vendor           -> INVALID
#   2. amount > 100000     -> FINANCE_REVIEW
#   3. amount >= 25000     -> MANAGER_REVIEW  (25000 and 100000 both land here)
#   4. anything else       -> STANDARD
def determine_approval(invoice) -> str:
    if not invoice.vendor:
        return "INVALID"
    if invoice.amount > 100000:
        return "FINANCE_REVIEW"
    if invoice.amount >= 25000:
        return "MANAGER_REVIEW"
    return "STANDARD"

# a new invoice is always stored as PENDING; refuse an id that is already taken
def prepare_new_invoice(existing_invoices, invoice):
    if any(existing.id == invoice.id for existing in existing_invoices):
        raise DuplicateInvoiceError(f"Invoice {invoice.id} already exists")
    vendor = invoice.vendor.strip() if invoice.vendor else None
    return invoice.model_copy(update={"vendor": vendor or None, "status": "PENDING"})
