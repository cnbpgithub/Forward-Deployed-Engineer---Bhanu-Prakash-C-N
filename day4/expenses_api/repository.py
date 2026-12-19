"""Data access for expenses. This is the ONLY file that talks to PostgreSQL.

All values are passed with %s placeholders, never formatted into the SQL.
Note: amount comes back from PostgreSQL as a Decimal.
"""

from typing import Optional

from database import get_connection


def get_all_expenses() -> list[dict]:
    """Return every expense, ordered by id."""
    with get_connection() as conn:
        return conn.execute(
            "SELECT id, employee, category, amount, status FROM expenses ORDER BY id"
        ).fetchall()


def get_expense(expense_id: int) -> Optional[dict]:
    """Return one expense, or None if the id does not exist."""
    with get_connection() as conn:
        return conn.execute(
            "SELECT id, employee, category, amount, status FROM expenses WHERE id = %s",
            (expense_id,),
        ).fetchone()


def add_expense(expense: dict) -> dict:
    """Insert one expense and return the stored row."""
    with get_connection() as conn:
        return conn.execute(
            """
            INSERT INTO expenses (id, employee, category, amount, status)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id, employee, category, amount, status
            """,
            (
                expense["id"],
                expense.get("employee"),
                expense["category"],
                expense["amount"],
                expense.get("status", "PENDING"),
            ),
        ).fetchone()


def delete_expense(expense_id: int) -> bool:
    """Delete one expense. Return True if a row was deleted, else False."""
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM expenses WHERE id = %s", (expense_id,))
        return cur.rowcount > 0
