# The thin waiter: takes the order, asks the storekeeper and the chef, serves the result.
# It never opens a file and never decides an approval itself.
from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from models import Invoice
from repository import load_invoices, save_invoices
from service import (
    DuplicateInvoiceError,
    InvoiceNotFoundError,
    determine_approval,
    find_invoice,
    prepare_new_invoice,
    remove_invoice,
)

app = FastAPI()

# ask the storekeeper for the rows and turn each one into an Invoice
def get_all_invoices() -> list[Invoice]:
    return [Invoice(**row) for row in load_invoices()]

# hand a list of Invoices back to the storekeeper to be written
def save_all_invoices(invoices: list[Invoice]) -> None:
    save_invoices([invoice.model_dump() for invoice in invoices])

# return all invoices, each with an "approval" field decided by service.py
@app.get("/invoices", status_code=200)
async def get_invoices():
    return [
        {**invoice.model_dump(), "approval": determine_approval(invoice)}
        for invoice in get_all_invoices()
    ]

# return only the approval decision for one invoice as plain text (e.g. MANAGER_REVIEW),
# or 404 if the id does not exist
@app.get("/invoices/{invoice_id}", status_code=200, response_class=PlainTextResponse)
async def get_invoice(invoice_id: int):
    invoice = find_invoice(get_all_invoices(), invoice_id)
    if invoice is None:
        raise HTTPException(status_code=404, detail=f"Invoice {invoice_id} not found")
    return determine_approval(invoice)

# create a new invoice, e.g. {"id": 11, "vendor": "Test Co", "amount": 30000}
# bad or missing fields are rejected by FastAPI with 422 before we get here
@app.post("/invoices", status_code=201)
async def create_invoice(invoice: Invoice):
    invoices = get_all_invoices()
    try:
        new_invoice = prepare_new_invoice(invoices, invoice)
    except DuplicateInvoiceError as e:
        raise HTTPException(status_code=409, detail=str(e))

    save_all_invoices(invoices + [new_invoice])
    return {**new_invoice.model_dump(), "approval": determine_approval(new_invoice)}

# delete one invoice, e.g. DELETE /invoices/11 -> 200; an unknown id -> 404
@app.delete("/invoices/{invoice_id}", status_code=200)
async def delete_invoice(invoice_id: int):
    try:
        remaining, deleted = remove_invoice(get_all_invoices(), invoice_id)
    except InvoiceNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))

    save_all_invoices(remaining)
    return {"message": f"Invoice {invoice_id} deleted", "invoice": deleted.model_dump()}
