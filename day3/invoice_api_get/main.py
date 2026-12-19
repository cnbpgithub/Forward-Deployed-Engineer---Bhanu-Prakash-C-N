# The thin waiter: takes the order, asks the storekeeper and the chef, serves the result.
# It never opens a file and never decides an approval itself.
from collections import Counter

from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from models import Invoice
from repository import load_invoices
from service import determine_approval, find_invoice

app = FastAPI()

# ask the storekeeper for the rows and turn each one into an Invoice
def get_all_invoices() -> list[Invoice]:
    return [Invoice(**row) for row in load_invoices()]

# return all invoices, each with an "approval" field decided by service.py;
# with ?approval=MANAGER_REVIEW only the invoices with that approval are returned
@app.get("/invoices", status_code=200)
async def get_invoices(approval: str | None = None) -> list[dict]:
    results = [
        {**invoice.model_dump(), "approval": determine_approval(invoice)}
        for invoice in get_all_invoices()
    ]
    if approval is not None:
        results = [row for row in results if row["approval"] == approval.upper()]
    return results

# return the number of invoices per approval, e.g. {"STANDARD": 3, "INVALID": 1}
@app.get("/summary", status_code=200)
async def get_summary() -> dict[str, int]:
    return dict(Counter(determine_approval(invoice) for invoice in get_all_invoices()))

# return only the approval decision for one invoice as plain text (e.g. MANAGER_REVIEW),
# or 404 if the id does not exist
@app.get("/invoices/{invoice_id}", status_code=200, response_class=PlainTextResponse)
async def get_invoice(invoice_id: int) -> str:
    invoice = find_invoice(get_all_invoices(), invoice_id)
    if invoice is None:
        raise HTTPException(status_code=404, detail=f"Invoice {invoice_id} not found")
    return determine_approval(invoice)
