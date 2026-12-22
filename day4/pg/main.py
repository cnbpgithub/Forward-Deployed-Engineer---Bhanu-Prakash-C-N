#  main  -->    services.py  -->  repository.py  -->  invoices table (PostgreSQL)

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from services import get_invoice, get_invoices, create_invoice, update_invoice, delete_invoice
from models import Invoice

app = FastAPI()

# CORS: let the browser page (day6/Classroom_Assignment_3/index.html), which runs on a
# different origin, call this API. Without it the browser blocks the fetch() responses.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/invoices")
async def get_invoices_endpoint():
    return get_invoices()

@app.get("/invoices/{invoice_id}")
async def get_invoice_endpoint(invoice_id: str):
    invoice = get_invoice(invoice_id)
    if invoice is None:
        raise HTTPException(status_code=404, detail=f"Invoice {invoice_id} not found")
    return invoice

@app.post("/invoices", status_code=201)
async def create_invoice_endpoint(invoice: Invoice):
    try:
        return create_invoice(invoice)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))

@app.put("/invoices/{invoice_id}")
async def update_invoice_endpoint(invoice_id: str, invoice: Invoice):
    try:
        updated = update_invoice(invoice_id, invoice)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if updated is None:
        raise HTTPException(status_code=404, detail=f"Invoice {invoice_id} not found")
    return updated

@app.delete("/invoices/{invoice_id}")
async def delete_invoice_endpoint(invoice_id: str):
    if not delete_invoice(invoice_id):
        raise HTTPException(status_code=404, detail=f"Invoice {invoice_id} not found")
    return {"message": f"Invoice {invoice_id} deleted"}
