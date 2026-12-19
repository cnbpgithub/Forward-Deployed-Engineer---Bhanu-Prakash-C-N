# The storekeeper: the only file allowed to use open() or json.
# It reads and writes data; it never applies a business rule.
import json
from pathlib import Path

# day3/data/newinvoices.json, found from this file's location so it works from any working directory
DATA_FILE = Path(__file__).parent.parent / "data" / "newinvoices.json"

# read the invoices file and return a list of dicts ([] if the file is missing)
def load_invoices() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

# write the list of dicts back to the file
def save_invoices(invoices: list[dict]) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(invoices, f, indent=2)
