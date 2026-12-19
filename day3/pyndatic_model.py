from pydantic import BaseModel, Field
from typing import Optional

class Invoice(BaseModel):
    invoice_id: str
    vendor_name: Optional[str] = Field(default=None, description="Name of the vendor")
    amount: float = Field(gt=0, description="Amount of the invoice, must be greater than zero")
    status: str = "PENDING"
    address: Address

class Address(BaseModel):
    street: str
    city: str
    state: Optional[str] = Field(default=None, description="State of the address")
    zip: str


invoice = Invoice(
    invoice_id = "INV-101",
    vendor_name = "ABC Ltd",
    amount = 85000,
    status = "PENDING",
    address = Address (
                street = "456 Oak Ave",
                city = "Los Angeles",
                state = "CA",
                zip = "90210"
    )
)

print(invoice)
