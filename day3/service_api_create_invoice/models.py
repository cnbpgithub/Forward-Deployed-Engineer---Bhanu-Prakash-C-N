from typing import Literal

from pydantic import BaseModel, Field

InvoiceStatus = Literal["PENDING", "APPROVED", "PAID", "REJECTED"]


class Address(BaseModel):
    street: str = Field(min_length=1, description="Street address, must not be empty")
    city: str = Field(min_length=1, description="City name, must not be empty")
    state: str = Field(pattern=r"^[A-Z]{2}$", description="Two-letter state code, e.g. NY")
    zip: str = Field(pattern=r"^\d{5}$", description="Five-digit ZIP code, e.g. 10001")


# request body: what the client sends to create an invoice
class InvoiceCreate(BaseModel):
    invoice_id: str = Field(min_length=1, description="Invoice id in the form INV-<number>, e.g. INV-111")
    vendor_name: str = Field(min_length=1, description="Name of the vendor, must not be empty")
    amount: float = Field(gt=0, description="Amount of the invoice, must be greater than zero")
    status: InvoiceStatus = Field(default="PENDING", description="New invoices must start as PENDING")
    address: Address


# response body: the invoice as it was saved
class Invoice(BaseModel):
    invoice_id: str = Field(pattern=r"^INV-\d+$", description="Invoice id in the form INV-<number>")
    vendor_name: str
    amount: float
    status: InvoiceStatus
    address: Address
