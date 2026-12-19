# The chef: only business rules. No file access, no FastAPI here.
from models import Invoice

# Rules are checked in this order:
#   1. no vendor           -> INVALID
#   2. amount > 100000     -> FINANCE_REVIEW
#   3. amount >= 25000     -> MANAGER_REVIEW  (25000 and 100000 both land here)
#   4. anything else       -> STANDARD
def determine_approval(invoice: Invoice) -> str:
    if not invoice.vendor:
        return "INVALID"
    if invoice.amount > 100000:
        return "FINANCE_REVIEW"
    if invoice.amount >= 25000:
        return "MANAGER_REVIEW"
    return "STANDARD"

# return the invoice whose id matches, or None if there is none
def find_invoice(invoices: list[Invoice], invoice_id: int) -> Invoice | None:
    for invoice in invoices:
        if invoice.id == invoice_id:
            return invoice
    return None
