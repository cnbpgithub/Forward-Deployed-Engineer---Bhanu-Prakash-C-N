# The thin waiter: takes the order, asks the storekeeper and the chef, serves the result.
# It never opens a file and never decides an approval itself.
from fastapi import FastAPI
from models import Invoice
from repository import load_invoices
from service import determine_approval

app = FastAPI()

# return all invoices, each with an "approval" field decided by service.py
@app.get("/invoices", status_code=200)
async def get_invoices():
    invoices = [Invoice(**row) for row in load_invoices()]
    return [
        {**invoice.model_dump(), "approval": determine_approval(invoice)}
        for invoice in invoices
    ]
