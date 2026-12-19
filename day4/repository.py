# methods for reading, writing, updating, and deleting invoices from a JSON file
# read for single invoice, read for all invoices
import json

data = "data/invoices.json"

# read all the invoices from the JSON file
def read_invoices():
    with open(data, "r") as f:
        invoices = json.load(f)
    return invoices

# read a single invoice from the JSON file
def read_invoice(invoice_id):
    invoices = read_invoices()
    for invoice in invoices:
        if invoice["invoice_id"] == invoice_id:
            return invoice
    return None

# write a new invoice to the JSON file
def write_invoice(invoice):
    invoices = read_invoices()
    # append the new invoice to the list of invoices and write it back to the JSON file
    invoices.append(invoice)
    with open(data, "w") as f:
        json.dump(invoices, f, indent=4)

# update an existing invoice in the JSON file
def update_invoice(invoice_id, updated_invoice):
    invoices = read_invoices()
    for i, invoice in enumerate(invoices):
        if invoice["invoice_id"] == invoice_id:
            invoices[i] = updated_invoice
            break
    # write the updated invoices back to the JSON file
    with open(data, "w") as f:
        json.dump(invoices, f, indent=4)

# delete an existing invoice from the JSON file
def delete_invoice(invoice_id):
    invoices_old = read_invoices()
    invoices_new = [invoice for invoice in invoices_old
                    if invoice["invoice_id"] != invoice_id]
    with open(data, "w") as f:
        json.dump(invoices_new, f, indent=4)
