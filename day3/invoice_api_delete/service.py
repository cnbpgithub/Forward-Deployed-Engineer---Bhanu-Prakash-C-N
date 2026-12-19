# The chef: only business rules. No file access, no FastAPI here.

# raised when an invoice with the same id is already stored
class DuplicateInvoiceError(Exception):
    pass

# raised when no invoice has the requested id
class InvoiceNotFoundError(Exception):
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

# return the invoice whose id matches, or None if there is none
def find_invoice(invoices, invoice_id: int):
    for invoice in invoices:
        if invoice.id == invoice_id:
            return invoice
    return None

# a new invoice is always stored as PENDING; refuse an id that is already taken
def prepare_new_invoice(existing_invoices, invoice):
    if find_invoice(existing_invoices, invoice.id) is not None:
        raise DuplicateInvoiceError(f"Invoice {invoice.id} already exists")
    vendor = invoice.vendor.strip() if invoice.vendor else None
    return invoice.model_copy(update={"vendor": vendor or None, "status": "PENDING"})

# return (the invoices that remain, the removed invoice); refuse an id that does not exist
def remove_invoice(invoices, invoice_id: int):
    target = find_invoice(invoices, invoice_id)
    if target is None:
        raise InvoiceNotFoundError(f"Invoice {invoice_id} not found")
    remaining = [invoice for invoice in invoices if invoice.id != invoice_id]
    return remaining, target
