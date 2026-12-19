# logic - read, write, update, delete invoices from json file

#  main  -->    service.py  -->  repository.py  -->  data/invoices.json file   

import repository

def get_invoice(invoice_id):
    # return the record exactly as stored in the json file, or None if it does not exist
    try:
        return repository.read_invoice(invoice_id)
    except FileNotFoundError:
        return None

def get_invoices():
    # return every record exactly as stored in the json file
    try:
        return repository.read_invoices()
    except FileNotFoundError:
        return []

def create_invoice(invoice):
    # do not allow two invoices with the same invoice_id
    if repository.read_invoice(invoice.invoice_id) is not None:
        raise ValueError(f"Invoice {invoice.invoice_id} already exists")
    repository.write_invoice(invoice.model_dump())
    return invoice

def update_invoice(invoice_id, invoice):
    # the invoice_id in the body must match the one in the url
    if invoice.invoice_id != invoice_id:
        raise ValueError(f"invoice_id in body ({invoice.invoice_id}) does not match url ({invoice_id})")
    # return None if there is no invoice to update
    if repository.read_invoice(invoice_id) is None:
        return None
    repository.update_invoice(invoice_id, invoice.model_dump())
    return invoice

def delete_invoice(invoice_id):
    # return False if there is no invoice to delete
    if repository.read_invoice(invoice_id) is None:
        return False
    repository.delete_invoice(invoice_id)
    return True





