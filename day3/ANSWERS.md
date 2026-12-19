# Answers for day3/invoice_api_get

## 1. Why does `main.py` not call `open()` directly?

`main.py` is only the HTTP layer: it receives requests and returns responses. Reading and writing data belongs to `repository.py`, so `main.py` does not need to change if storage changes.

## 2. If the JSON file became a PostgreSQL database, which file would change? Which files would not?

Only `repository.py` would change: `load_invoices()` and `save_invoices()` would run SQL instead of using `open()` and `json`.
`main.py`, `service.py` and `models.py` would stay the same, because they only see lists of dicts or `Invoice` objects, never the storage.

## 3. Where did the missing-vendor rule go, in `models.py` or `service.py`? Why?

It went in `service.py` (`if not invoice.vendor: return "INVALID"`), because a missing vendor is a business decision, not a data-shape error.
`models.py` keeps `vendor` optional so that the invoice still loads. If the model rejected it, the invoice could never be marked INVALID.
