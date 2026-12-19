from service import create_invoice, DuplicateInvoiceError
from fastapi import FastAPI, HTTPException
from models import Invoice, InvoiceCreate

app = FastAPI()


@app.post("/invoices", response_model=Invoice, status_code=201)
async def create_invoice_endpoint(invoice: InvoiceCreate):
    # bad field types / missing fields in the body are rejected by FastAPI with 422 before we get here
    try:
        return create_invoice(invoice)
    except DuplicateInvoiceError as e:
        # an invoice with this id already exists
        raise HTTPException(status_code=409, detail=str(e))
    except ValueError as e:
        # bad invoice_id format or a broken business rule -> client error
        raise HTTPException(status_code=400, detail=str(e))
