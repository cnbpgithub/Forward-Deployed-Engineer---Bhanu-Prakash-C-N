from pydantic import BaseModel, Field
from typing import Optional

class Invoice(BaseModel):
    invoice_id: str
    vendor_name: Optional[str] = Field(default=None, description="Name of the vendor")
    amount: float = Field(gt=0, description="Amount of the invoice, must be greater than zero")
    status: str = "PENDING"
