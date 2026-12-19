"""FastAPI app for expenses.

No file access, no JSON handling, no SQL here: requests go to the repository
(the storekeeper) for data and to the service (the chef) for decisions.
"""

from fastapi import FastAPI, HTTPException

import repository
import service
from models import Expense, ExpenseWithApproval

app = FastAPI(title="Expenses API")


@app.get("/expenses")
def list_expenses() -> list[ExpenseWithApproval]:
    return [service.with_approval(e) for e in repository.get_all_expenses()]


@app.get("/expenses/{expense_id}")
def read_expense(expense_id: int) -> ExpenseWithApproval:
    expense = repository.get_expense(expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail=f"Expense {expense_id} not found")
    return service.with_approval(expense)


@app.post("/expenses")
def create_expense(expense: Expense) -> ExpenseWithApproval:
    if repository.get_expense(expense.id) is not None:
        raise HTTPException(status_code=400, detail=f"Expense {expense.id} already exists")
    saved = repository.add_expense(expense.model_dump())
    return service.with_approval(saved)


@app.delete("/expenses/{expense_id}")
def remove_expense(expense_id: int) -> dict:
    if not repository.delete_expense(expense_id):
        raise HTTPException(status_code=404, detail=f"Expense {expense_id} not found")
    return {"deleted": expense_id}


@app.get("/summary")
def get_summary() -> dict:
    return service.summarize(repository.get_all_expenses())
