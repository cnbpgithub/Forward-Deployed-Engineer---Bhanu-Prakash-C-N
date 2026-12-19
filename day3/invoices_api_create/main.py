# The thin waiter: takes the order, asks the storekeeper and the chef, serves the result.
# It never opens a file and never decides an approval itself.
from fastapi import FastAPI, HTTPException
from models import Invoice
from repository import load_invoices, save_invoices
from service import DuplicateInvoiceError, determine_approval, prepare_new_invoice

app = FastAPI()

# create a new invoice, e.g. {"id": 11, "vendor": "Test Co", "amount": 30000}
# bad or missing fields are rejected by FastAPI with 422 before we get here
@app.post("/invoices", status_code=201)
async def create_invoice(invoice: Invoice):
    rows = load_invoices()
    existing = [Invoice(**row) for row in rows]
    try:
        new_invoice = prepare_new_invoice(existing, invoice)
    except DuplicateInvoiceError as e:
        raise HTTPException(status_code=409, detail=str(e))

    rows.append(new_invoice.model_dump())
    save_invoices(rows)
    return {**new_invoice.model_dump(), "approval": determine_approval(new_invoice)}
