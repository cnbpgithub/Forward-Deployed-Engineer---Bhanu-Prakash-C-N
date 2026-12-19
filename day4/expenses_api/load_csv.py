"""Read data/expenses.csv, clean it, and write data/expenses.json."""

import csv
import json
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
CSV_PATH = DATA_DIR / "expenses.csv"
JSON_PATH = DATA_DIR / "expenses.json"


def load_expenses(csv_path: Path) -> tuple[list[dict], list[str]]:
    """Return (loaded records, ids of skipped rows in the order they were skipped)."""
    records: list[dict] = []
    skipped: list[str] = []
    seen_ids: set[int] = set()

    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            raw_id = (row.get("id") or "").strip()

            try:
                expense_id = int(raw_id)
                amount = float(row["amount"])
            except (ValueError, TypeError):
                skipped.append(raw_id)
                continue

            if amount <= 0:
                skipped.append(raw_id)
                continue

            if expense_id in seen_ids:
                skipped.append(raw_id)
                continue
            seen_ids.add(expense_id)

            employee = (row.get("employee") or "").strip() or None

            records.append({
                "id": expense_id,
                "employee": employee,
                "category": (row.get("category") or "").strip(),
                "amount": amount,
                "status": "PENDING",
            })

    return records, skipped


def main() -> None:
    records, skipped = load_expenses(CSV_PATH)

    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)

    print(f"Loaded {len(records)}, skipped {len(skipped)} (ids {', '.join(skipped)})")


if __name__ == "__main__":
    main()
