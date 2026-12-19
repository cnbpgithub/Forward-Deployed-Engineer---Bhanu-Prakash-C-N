"""Business rules for expenses. Pure functions: no files, no database, no FastAPI."""

FINANCE_LIMIT = 50000
MANAGER_LIMIT = 10000
EQUIPMENT_LIMIT = 5000

APPROVALS = ("AUTO_APPROVE", "MANAGER_REVIEW", "FINANCE_REVIEW", "INVALID")


def determine_approval(expense: dict) -> str:
    """Return the approval for one expense. The first rule that matches wins.

    1. no employee name                         -> INVALID
    2. amount > 50000                           -> FINANCE_REVIEW
    3. amount >= 10000                          -> MANAGER_REVIEW  (50000 lands here)
    4. category EQUIPMENT and amount >= 5000    -> MANAGER_REVIEW
    5. anything else                            -> AUTO_APPROVE
    """
    employee = expense.get("employee")
    amount = expense["amount"]

    if employee is None or not str(employee).strip():
        return "INVALID"
    if amount > FINANCE_LIMIT:
        return "FINANCE_REVIEW"
    if amount >= MANAGER_LIMIT:
        return "MANAGER_REVIEW"
    if expense.get("category") == "EQUIPMENT" and amount >= EQUIPMENT_LIMIT:
        return "MANAGER_REVIEW"
    return "AUTO_APPROVE"


def with_approval(expense: dict) -> dict:
    """Return a copy of the expense with an "approval" key added."""
    return {**expense, "approval": determine_approval(expense)}


def summarize(expenses: list[dict]) -> dict:
    """Return counts and totals for a list of expenses."""
    by_approval = {approval: 0 for approval in APPROVALS}
    by_category: dict[str, float] = {}
    total_amount = 0.0

    for expense in expenses:
        # float() because rows from PostgreSQL carry amount as a Decimal,
        # and Decimal + float raises TypeError.
        amount = float(expense["amount"])
        total_amount += amount
        by_approval[determine_approval(expense)] += 1
        category = expense["category"]
        by_category[category] = by_category.get(category, 0.0) + amount

    return {
        "total_claims": len(expenses),
        "total_amount": round(total_amount, 2),
        "by_approval": by_approval,
        "by_category": {cat: round(total, 2) for cat, total in by_category.items()},
    }
