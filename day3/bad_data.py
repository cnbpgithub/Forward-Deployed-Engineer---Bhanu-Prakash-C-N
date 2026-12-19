from pydantic import BaseModel, ValidationError, Field
from typing import Optional

class Invoice(BaseModel):
    invoice_id: str
    vendor_name: Optional[str] = Field(default=None, description="Name of the vendor")
    amount: float = Field(gt=0, description="Amount of the invoice, must be greater than zero")
    status: str = "PENDING"

    
bad_invoice_data = [
    {
        "invoice_id": "INV-101",
        "vendor_name": "ABC Ltd",
        "amount": -85000,
        "status": "PENDING"
    },
    {
        "invoice_id": "INV-102",
        "amount": "1,42,500",
        "status": "PENDING"
    },
    {
        "invoice_id": "INV-103",
        "vendor_name": "Delta Ltd",
        "amount": 100,
        "status": ""
    },
    {
        "invoice_id": "INV-104",
        "vendor_name": "Nova Inc",
        "amount": "five lakh",
        "status": "PENDING"
    },
    {
        "invoice_id": "INV-105",
        "vendor_name": "Charlie",
        "amount": "₹ 75000",
        "status": "null"
    },
    {
        "invoice_id": "INV-105",
        "vendor_name": "Charlie",
        "amount": 0,
        "status": "null"
    },
    {
        "invoice_id": "INV-105",
        "vendor_name": "Charlie",
        "amount": "70000",
        "status": "null"
    },
    {
        "vendor_name": "Charlie",
        "amount": "70000",
        "status": "null"
    }
]


for data in bad_invoice_data:
    try:
        invoice = Invoice(**data)
        print(invoice)
    except ValidationError as e:
        print(f"Validation error for data {data}: {e}")

