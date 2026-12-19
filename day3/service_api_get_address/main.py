from service import get_address_by_invoice_id
from fastapi import FastAPI, HTTPException
from pydantic import ValidationError
from models import InvoiceAddress

app = FastAPI()


@app.get("/invoices/{invoice_id}/address", response_model=InvoiceAddress)
async def get_invoice_address_endpoint(invoice_id: str):
    try:
        return get_address_by_invoice_id(invoice_id)
    except ValidationError as e:
        # address stored in the data file failed model validation -> server-side data problem
        # (must come before ValueError, because ValidationError is a subclass of it)
        raise HTTPException(status_code=500, detail=f"Stored address data is invalid: {e.errors()}")
    except ValueError as e:
        # bad invoice_id format -> client error
        raise HTTPException(status_code=400, detail=str(e))
    except LookupError as e:
        # invoice not found or has no address
        raise HTTPException(status_code=404, detail=str(e))
