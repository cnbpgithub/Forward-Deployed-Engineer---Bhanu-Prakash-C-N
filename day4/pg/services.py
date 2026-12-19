# logic - read, write, update, delete invoices (storage is handled by repository.py)

#  main  -->    services.py  -->  repository.py  -->  invoices table (PostgreSQL)   

import repository

# Approval rules, checked in this order (same as day3):
#   1. no vendor           -> INVALID
#   2. amount > 100000     -> FINANCE_REVIEW
#   3. amount >= 25000     -> MANAGER_REVIEW
#   4. anything else       -> STANDARD
def determine_approval(invoice) -> str:
    if not invoice.vendor_name:
        return "INVALID"
    if invoice.amount > 100000:
        return "FINANCE_REVIEW"
    if invoice.amount >= 25000:
        return "MANAGER_REVIEW"
    return "STANDARD"

def get_invoice(invoice_id):
    # return the record exactly as stored in the database, or None if it does not exist
    try:
        return repository.read_invoice(invoice_id)
    except FileNotFoundError:
        return None

def get_invoices():
    # return every record exactly as stored in the database
    try:
        return repository.read_invoices()
    except FileNotFoundError:
        return []

def create_invoice(invoice):
    # do not allow two invoices with the same invoice_id
    if repository.read_invoice(invoice.invoice_id) is not None:
        raise ValueError(f"Invoice {invoice.invoice_id} already exists")
    repository.write_invoice({**invoice.model_dump(), "approval": determine_approval(invoice)})
    return invoice

def update_invoice(invoice_id, invoice):
    # the invoice_id in the body must match the one in the url
    if invoice.invoice_id != invoice_id:
        raise ValueError(f"invoice_id in body ({invoice.invoice_id}) does not match url ({invoice_id})")
    # return None if there is no invoice to update
    if repository.read_invoice(invoice_id) is None:
        return None
    repository.update_invoice(
        invoice_id, {**invoice.model_dump(), "approval": determine_approval(invoice)}
    )
    return invoice

def delete_invoice(invoice_id):
    # return False if there is no invoice to delete
    if repository.read_invoice(invoice_id) is None:
        return False
    repository.delete_invoice(invoice_id)
    return True





