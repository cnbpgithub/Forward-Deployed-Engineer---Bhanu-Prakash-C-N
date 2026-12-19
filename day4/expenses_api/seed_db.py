"""Load data/expenses.json into the expenses table.

The table is cleared first, so running this twice does not create duplicates.
"""

import json
from pathlib import Path

from database import get_connection

JSON_PATH = Path(__file__).parent / "data" / "expenses.json"

INSERT_SQL = """
    INSERT INTO expenses (id, employee, category, amount, status)
    VALUES (%s, %s, %s, %s, %s)
"""


def main() -> None:
    with open(JSON_PATH, encoding="utf-8") as f:
        records = json.load(f)

    rows = [
        (r["id"], r["employee"], r["category"], r["amount"], r["status"])
        for r in records
    ]

    # One transaction: the delete and the inserts are committed together,
    # or rolled back together if anything fails.
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM expenses")
            cur.executemany(INSERT_SQL, rows)
            cur.execute("SELECT COUNT(*) AS count FROM expenses")
            count = cur.fetchone()["count"]

    print(f"Seeded {count} expenses into the expenses table")


if __name__ == "__main__":
    main()
