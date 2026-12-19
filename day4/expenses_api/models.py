"""Pydantic models for the expenses API."""

from typing import Optional

from pydantic import BaseModel, Field


class Expense(BaseModel):
    id: int
    employee: Optional[str] = None
    category: str
    amount: float = Field(gt=0)
    status: str = "PENDING"


class ExpenseWithApproval(Expense):
    """An expense as the API returns it. Declaring amount as float here turns
    PostgreSQL's Decimal into a JSON number instead of a string."""

    approval: str
