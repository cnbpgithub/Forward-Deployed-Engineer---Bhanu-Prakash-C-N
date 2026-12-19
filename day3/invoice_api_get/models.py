from pydantic import BaseModel, Field
from typing import Optional

class Invoice(BaseModel):
    id: int
    vendor: Optional[str] = Field(default=None, description="Name of the vendor")
    amount: float = Field(gt=0, description="Amount of the invoice, must be greater than zero")
    status: str = "PENDING"
