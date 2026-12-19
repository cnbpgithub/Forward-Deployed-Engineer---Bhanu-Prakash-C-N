# Verification for day4/expenses_api

All results below come from running the code against the `expensedb` PostgreSQL database.

## 1. load_csv.py

```
Loaded 13, skipped 3 (ids 9, 10, 5)
```

| Skipped id | Reason |
|---|---|
| 9 | amount `abc` cannot be converted (ValueError) |
| 10 | amount `-250` is not greater than 0 |
| 5 (second row) | duplicate id; the first row (52000) is kept |

`data/expenses.json` holds 13 records. Id 7 has `"employee": null` and was kept, so the chef can mark it INVALID.

## 2. seed_db.py

`seed_db.py` clears the table and inserts the rows in one transaction, using `%s` placeholders.
Running it twice still leaves 13 rows:

```
SELECT COUNT(*) FROM expenses;   -> 13
```

## 3. GET /expenses compared with the expected approvals

All 13 rows match the expected table, in id order, with no extra ids.

| id | employee | category | amount | approval | match |
|---:|---|---|---:|---|:---:|
| 1 | Asha Raman | TRAVEL | 4200.00 | AUTO_APPROVE | ✓ |
| 2 | Brian Cole | MEALS | 850.50 | AUTO_APPROVE | ✓ |
| 3 | Chitra Devi | EQUIPMENT | 5000.00 | MANAGER_REVIEW | ✓ |
| 4 | Dev Patel | TRAINING | 10000.00 | MANAGER_REVIEW | ✓ |
| 5 | Elena Ruiz | TRAVEL | 52000.00 | FINANCE_REVIEW | ✓ |
| 6 | Farid Khan | EQUIPMENT | 4999.99 | AUTO_APPROVE | ✓ |
| 7 | (none) | MEALS | 1200.00 | INVALID | ✓ |
| 8 | Gita Menon | TRAINING | 50000.00 | MANAGER_REVIEW | ✓ |
| 11 | Jon Park | EQUIPMENT | 75000.00 | FINANCE_REVIEW | ✓ |
| 12 | Kavya Nair | MEALS | 300.00 | AUTO_APPROVE | ✓ |
| 13 | Liam Chen | TRAINING | 9999.99 | AUTO_APPROVE | ✓ |
| 14 | Maya Iyer | TRAVEL | 15000.00 | MANAGER_REVIEW | ✓ |
| 15 | Noah Fox | EQUIPMENT | 12000.00 | MANAGER_REVIEW | ✓ |

### Boundary cases

| Case | Expected | Got |
|---|---|---|
| exactly 50000 (id 8) | MANAGER_REVIEW | MANAGER_REVIEW |
| exactly 10000 (id 4) | MANAGER_REVIEW | MANAGER_REVIEW |
| 9999.99 (id 13) | AUTO_APPROVE | AUTO_APPROVE |
| EQUIPMENT 5000 (id 3) | MANAGER_REVIEW | MANAGER_REVIEW |
| EQUIPMENT 4999.99 (id 6) | AUTO_APPROVE | AUTO_APPROVE |
| no employee (id 7) | INVALID | INVALID |

## 4. Other endpoints

| Request | Status | Response |
|---|---|---|
| `GET /expenses/8` | 200 | the expense with `"approval": "MANAGER_REVIEW"` |
| `GET /expenses/999` | 404 | `Expense 999 not found` |
| `POST /expenses` with a new id | 200 | the saved expense with its approval |
| `POST /expenses` with an existing id | 400 | `Expense 50 already exists` |
| `POST /expenses` with `"amount": "abc"` | 422 | Input should be a valid number |
| `POST /expenses` with `"amount": -5` | 422 | Input should be greater than 0 |
| `DELETE /expenses/50` | 200 | `{"deleted": 50}` |
| `DELETE /expenses/50` again | 404 | `Expense 50 not found` |

## 5. GET /summary

```json
{
  "total_claims": 13,
  "total_amount": 240550.48,
  "by_approval": {"AUTO_APPROVE": 5, "MANAGER_REVIEW": 5, "FINANCE_REVIEW": 2, "INVALID": 1},
  "by_category": {"TRAVEL": 71200.0, "MEALS": 2350.5, "EQUIPMENT": 96999.99, "TRAINING": 69999.99}
}
```

## 6. Notes

- **Decimal from PostgreSQL.** `amount` comes back as a `Decimal`.
  - Comparisons in `determine_approval` work with it unchanged.
  - `summarize` converts each amount with `float()` before adding, because `Decimal + float` raises `TypeError`.
  - With this Pydantic version, FastAPI writes a `Decimal` as a JSON string (`"4200.00"`). The endpoints therefore return an `ExpenseWithApproval` model (in `models.py`) that declares `amount: float`, so the API returns a number (`4200.0`).
- **Layers.**
  - `main.py` has no `open()`, no `json` import and no SQL.
  - `repository.py` is the only file that talks to PostgreSQL.
  - `service.py` has no file access, database or FastAPI.
