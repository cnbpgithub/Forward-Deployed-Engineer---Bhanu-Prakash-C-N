from service import approve_invoice
from fastapi import FastAPI, HTTPException
from models import Invoice

app = FastAPI()

@app.post("/approve-invoice/")
async def approve_invoice_endpoint(invoice: Invoice):
    approval_status = approve_invoice(invoice)
    return {"invoice_id": invoice.invoice_id, "approval_status": approval_status}
