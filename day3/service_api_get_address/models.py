from pydantic import BaseModel, Field


class Address(BaseModel):
    street: str = Field(min_length=1, description="Street address, must not be empty")
    city: str = Field(min_length=1, description="City name, must not be empty")
    state: str = Field(pattern=r"^[A-Z]{2}$", description="Two-letter state code, e.g. NY")
    zip: str = Field(pattern=r"^\d{5}$", description="Five-digit ZIP code, e.g. 10001")


class InvoiceAddress(BaseModel):
    invoice_id: str = Field(pattern=r"^INV-\d+$", description="Invoice id in the form INV-<number>")
    vendor_name: str
    address: Address
