#-----------------------------------------------------------------------------
""" Activity 2: Inventory Management API (all endpoints in one app)

Run from this folder:
    uvicorn main:app --reload
Docs: http://127.0.0.1:8000/docs

Endpoints
  GET    /products                      list products (filters: category, low_stock)
  GET    /products/{product_id}         one product, 404 if missing
  POST   /products                      create a product, 201 / 409 duplicate name
  PUT    /products/{product_id}         replace all editable fields
  PATCH  /products/{product_id}         change only the fields that were sent
  DELETE /products/{product_id}         only when quantity = 0, 204 / 409 / 404
  POST   /products/{product_id}/sell    subtract stock, 409 if not enough
  POST   /products/{product_id}/restock add stock

Business rules
  1. product_name and category cannot be empty.
  2. product_name is unique, case-insensitive (409 if taken).
  3. unit_price > 0, at most two decimal places.
  4. quantity is a non-negative integer.
  5. reorder_level is a non-negative integer.
  6. Low stock = quantity <= reorder_level.
  7. A sale needs a positive integer quantity and enough stock.
  8. A restock adds a positive integer quantity; it never replaces the quantity.
  9. DELETE only when quantity == 0, otherwise 409 Conflict.

CSV handling
  - The CSV is created with its header on startup if it does not exist.
  - Values are read as strings and converted to int/float for calculations
    and for the API response.
  - Every change rewrites the whole file with one header row, into a temporary
    file first, which then replaces the original (no half-written CSV).
  - Nothing is written when validation fails.
  - product_id comes from a separate counter file that only goes up, so an id
    is never reused, even after the highest product is deleted and the server
    restarts.
  - A lock makes sure two requests never read-modify-write the CSV at the same
    time (see README for the production alternative). """
#-----------------------------------------------------------------------------

import csv
import os
import threading
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel


# Files live next to main.py, so the app works from any working directory
BASE_DIR = Path(__file__).parent
CSV_PATH = BASE_DIR / 'inventory.csv'
COUNTER_PATH = BASE_DIR / 'inventory_counter.txt'

# Column order of the CSV file (same as the header row)
fieldnames = ['product_id', 'product_name', 'category', 'unit_price', 'quantity', 'reorder_level']

# First id used when the inventory is empty and no counter exists yet
FIRST_ID = 201

# One lock for every CSV read and write.
# RLock (re-entrant) lets an endpoint hold the lock for its whole
# read-modify-write while the helpers below take it again inside.
csv_lock = threading.RLock()


# On startup: create the CSV and the id counter if they are missing
@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_csv_exists()
    ensure_counter_exists()
    yield


app = FastAPI(title="Inventory Management API", lifespan=lifespan)


#-----------------------------------------------------------------------------
# Request body models
# FastAPI returns 422 automatically if a field is missing or has the wrong
# type (for example quantity = 2.5 is rejected because it must be an int)
#-----------------------------------------------------------------------------

# POST and PUT: all five fields are required
class ProductIn(BaseModel):
    product_name: str
    category: str
    unit_price: float
    quantity: int
    reorder_level: int


# PATCH: every field is optional, only the sent ones change
class ProductPatch(BaseModel):
    product_name: Optional[str] = None
    category: Optional[str] = None
    unit_price: Optional[float] = None
    quantity: Optional[int] = None
    reorder_level: Optional[int] = None


# sell and restock: just a quantity
class QuantityIn(BaseModel):
    quantity: int


#-----------------------------------------------------------------------------
# GET /products
#-----------------------------------------------------------------------------
@app.get("/products")
def get_products(category: Optional[str] = None, low_stock: Optional[bool] = None):

    # Step 1: read all rows from the CSV file
    products = read_csv_file()

    # Step 2: apply each filter only if it was given (AND logic)
    result = []
    for product in products:

        # category filter: exact match, ignoring case
        if category and product['category'].strip().lower() != category.strip().lower():
            continue

        # low_stock filter (check "is not None" so low_stock=false still applies)
        if low_stock is not None and is_low_stock(product) != low_stock:
            continue

        result.append(to_response(product))

    # Step 3: return the matching products (empty list if none match)
    return result


#-----------------------------------------------------------------------------
# GET /products/{product_id}
#-----------------------------------------------------------------------------
@app.get("/products/{product_id}")
def get_product(product_id: int):
    products = read_csv_file()
    found = find_product(products, product_id)
    return to_response(found)


#-----------------------------------------------------------------------------
# POST /products
#-----------------------------------------------------------------------------
@app.post("/products", status_code=201)
def create_product(new_product: ProductIn):

    # Step 1: check rules 1, 3, 4, 5 on the input (422 if any rule fails)
    validate_fields(new_product.model_dump())

    with csv_lock:
        # Step 2: read all rows from the CSV file
        products = read_csv_file()

        # Step 3: the product_name must not already exist (rule 2)
        check_name_is_free(products, new_product.product_name)

        # Step 4: build the complete record with a new, never-used id
        record = {
            'product_id': str(next_product_id(products)),
            'product_name': new_product.product_name.strip(),
            'category': new_product.category.strip(),
            'unit_price': format_price(new_product.unit_price),
            'quantity': str(new_product.quantity),
            'reorder_level': str(new_product.reorder_level),
        }

        # Step 5: rewrite the CSV with the new row at the end and return it
        products.append(record)
        write_csv_file(products)

    return to_response(record)


#-----------------------------------------------------------------------------
# PUT /products/{product_id}
#-----------------------------------------------------------------------------
@app.put("/products/{product_id}")
def update_product(product_id: int, updated: ProductIn):

    with csv_lock:
        # Step 1: find the product (404 if missing)
        products = read_csv_file()
        found = find_product(products, product_id)

        # Step 2: check the business rules (422 / 409)
        validate_fields(updated.model_dump())
        check_name_is_free(products, updated.product_name, ignore_id=product_id)

        # Step 3: replace every editable field (product_id stays the same)
        found['product_name'] = updated.product_name.strip()
        found['category'] = updated.category.strip()
        found['unit_price'] = format_price(updated.unit_price)
        found['quantity'] = str(updated.quantity)
        found['reorder_level'] = str(updated.reorder_level)

        # Step 4: save and return the updated record
        write_csv_file(products)

    return to_response(found)


#-----------------------------------------------------------------------------
# PATCH /products/{product_id}
#-----------------------------------------------------------------------------
@app.patch("/products/{product_id}")
def patch_product(product_id: int, patch: ProductPatch):

    # Step 1: keep only the fields the client actually sent
    changes = patch.model_dump(exclude_unset=True)

    with csv_lock:
        # Step 2: find the product (404 if missing)
        products = read_csv_file()
        found = find_product(products, product_id)

        # Step 3: check the business rules on the sent fields only (422 / 409)
        validate_fields(changes)
        if 'product_name' in changes:
            check_name_is_free(products, changes['product_name'], ignore_id=product_id)

        # Step 4: update only the fields that were sent
        if 'product_name' in changes:
            found['product_name'] = changes['product_name'].strip()
        if 'category' in changes:
            found['category'] = changes['category'].strip()
        if 'unit_price' in changes:
            found['unit_price'] = format_price(changes['unit_price'])
        if 'quantity' in changes:
            found['quantity'] = str(changes['quantity'])
        if 'reorder_level' in changes:
            found['reorder_level'] = str(changes['reorder_level'])

        # Step 5: save and return the updated record
        write_csv_file(products)

    return to_response(found)


#-----------------------------------------------------------------------------
# DELETE /products/{product_id}
#-----------------------------------------------------------------------------
@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int):

    with csv_lock:
        # Step 1: find the product (404 if missing)
        products = read_csv_file()
        found = find_product(products, product_id)

        # Step 2: only a product with no stock left can be deleted (rule 9)
        quantity = int(found['quantity'])
        if quantity != 0:
            raise HTTPException(
                status_code=409,
                detail=f"Product {product_id} still has {quantity} in stock and cannot be deleted"
            )

        # Step 3: keep every other product and save
        remaining = [p for p in products if int(p['product_id']) != product_id]
        write_csv_file(remaining)

    # Step 4: 204 means success with an empty body
    return Response(status_code=204)


#-----------------------------------------------------------------------------
# POST /products/{product_id}/sell
#-----------------------------------------------------------------------------
@app.post("/products/{product_id}/sell")
def sell_product(product_id: int, sale: QuantityIn):

    # Step 1: the sold quantity must be a positive integer (rule 7)
    if sale.quantity <= 0:
        raise HTTPException(status_code=422, detail="quantity must be greater than zero")

    with csv_lock:
        # Step 2: find the product (404 if missing)
        products = read_csv_file()
        found = find_product(products, product_id)

        # Step 3: there must be enough stock (rule 7) - 409 before writing anything
        available = int(found['quantity'])
        if sale.quantity > available:
            raise HTTPException(
                status_code=409,
                detail=f"Not enough stock for product {product_id}: requested {sale.quantity}, available {available}"
            )

        # Step 4: subtract and save
        remaining_quantity = available - sale.quantity
        found['quantity'] = str(remaining_quantity)
        write_csv_file(products)

    # Step 5: total amount = quantity sold x unit price (rounded to 2 decimals)
    return {
        "product_id": product_id,
        "sold_quantity": sale.quantity,
        "remaining_quantity": remaining_quantity,
        "total_amount": round(sale.quantity * float(found['unit_price']), 2)
    }


#-----------------------------------------------------------------------------
# POST /products/{product_id}/restock
#-----------------------------------------------------------------------------
@app.post("/products/{product_id}/restock")
def restock_product(product_id: int, restock: QuantityIn):

    # Step 1: the restock quantity must be a positive integer (rule 8)
    if restock.quantity <= 0:
        raise HTTPException(status_code=422, detail="quantity must be greater than zero")

    with csv_lock:
        # Step 2: find the product (404 if missing)
        products = read_csv_file()
        found = find_product(products, product_id)

        # Step 3: add to the current stock - never replace it (rule 8)
        new_quantity = int(found['quantity']) + restock.quantity
        found['quantity'] = str(new_quantity)
        write_csv_file(products)

    return {
        "product_id": product_id,
        "added_quantity": restock.quantity,
        "new_quantity": new_quantity
    }


#-----------------------------------------------------------------------------
# Business-rule helpers
#-----------------------------------------------------------------------------

# Return the row with this id, or raise 404
def find_product(products, product_id):
    for product in products:
        if int(product['product_id']) == product_id:
            return product
    raise HTTPException(status_code=404, detail=f"Product {product_id} not found")


# Rule 2: no other product may have this name (ignoring case and spaces)
def check_name_is_free(products, name, ignore_id=None):
    for product in products:
        if ignore_id is not None and int(product['product_id']) == ignore_id:
            continue
        if product['product_name'].strip().lower() == name.strip().lower():
            raise HTTPException(status_code=409, detail=f"Product {name} already exists")


# Rules 1, 3, 4 and 5 on whichever fields are present in the dict
# (POST/PUT pass all five fields, PATCH passes only the sent ones)
def validate_fields(fields):
    # A field sent as null would blank out the value, so it is not allowed
    for field, value in fields.items():
        if value is None:
            raise HTTPException(status_code=422, detail=f"{field} cannot be null")

    # Rule 1: product_name and category cannot be empty (spaces only counts as empty)
    if 'product_name' in fields and fields['product_name'].strip() == '':
        raise HTTPException(status_code=422, detail="product_name cannot be empty")
    if 'category' in fields and fields['category'].strip() == '':
        raise HTTPException(status_code=422, detail="category cannot be empty")

    if 'unit_price' in fields:
        # Rule 3: unit_price must be greater than zero
        if fields['unit_price'] <= 0:
            raise HTTPException(status_code=422, detail="unit_price must be greater than zero")
        # Rule 3: at most two decimal places (19.99 ok, 19.999 not ok)
        if round(fields['unit_price'], 2) != fields['unit_price']:
            raise HTTPException(status_code=422, detail="unit_price can have at most two decimal places")

    # Rule 4: quantity must not be negative
    if 'quantity' in fields and fields['quantity'] < 0:
        raise HTTPException(status_code=422, detail="quantity cannot be negative")

    # Rule 5: reorder_level must not be negative
    if 'reorder_level' in fields and fields['reorder_level'] < 0:
        raise HTTPException(status_code=422, detail="reorder_level cannot be negative")


# Rule 6: a product is low stock when quantity <= reorder_level
def is_low_stock(product):
    return int(product['quantity']) <= int(product['reorder_level'])


# Turn the price into text for the CSV: 2200.0 -> "2200", 19.5 -> "19.5"
def format_price(price):
    if price == int(price):
        return str(int(price))
    return str(price)


# Convert a CSV row (all strings) into proper Python types for the API response
def to_response(row):
    return {
        'product_id': int(row['product_id']),
        'product_name': row['product_name'],
        'category': row['category'],
        'unit_price': float(row['unit_price']),
        'quantity': int(row['quantity']),
        'reorder_level': int(row['reorder_level']),
    }


#-----------------------------------------------------------------------------
# CSV and id-counter helpers
#-----------------------------------------------------------------------------

# Create the CSV with only the header row if it does not exist yet
def ensure_csv_exists():
    with csv_lock:
        if not CSV_PATH.exists():
            write_csv_file([])


# Create the counter file if it does not exist yet, starting from the
# highest id already in the CSV (so existing ids are never handed out again)
def ensure_counter_exists():
    with csv_lock:
        if not COUNTER_PATH.exists():
            highest = max((int(p['product_id']) for p in read_csv_file()), default=FIRST_ID - 1)
            write_counter(highest)


# Give out the next id and remember it in the counter file.
# max() with the CSV protects against a counter file that is behind
# (for example if someone added rows to the CSV by hand).
def next_product_id(products):
    last_used = read_counter()
    highest_in_csv = max((int(p['product_id']) for p in products), default=FIRST_ID - 1)
    new_id = max(last_used, highest_in_csv) + 1
    write_counter(new_id)
    return new_id


def read_counter():
    if not COUNTER_PATH.exists():
        return FIRST_ID - 1
    return int(COUNTER_PATH.read_text().strip())


def write_counter(value):
    replace_file_safely(COUNTER_PATH, lambda file: file.write(str(value)))


# Read the CSV file and return the products as a list of dictionaries (all strings)
def read_csv_file():
    with csv_lock:
        with open(CSV_PATH, mode='r', newline='') as file:
            return list(csv.DictReader(file))


# Rewrite the whole CSV: one header row, then every product in header order
def write_csv_file(products):
    def write_rows(file):
        csv_writer = csv.DictWriter(file, fieldnames=fieldnames)
        csv_writer.writeheader()
        csv_writer.writerows(products)

    replace_file_safely(CSV_PATH, write_rows)


# Write to a temporary file first, then swap it in with os.replace.
# If anything fails while writing, the original file is left untouched.
def replace_file_safely(path, write_function):
    temp_path = path.with_name(path.name + '.tmp')
    with csv_lock:
        try:
            # newline='' stops Windows from writing blank lines between rows
            with open(temp_path, mode='w', newline='') as file:
                write_function(file)
            os.replace(temp_path, path)
        finally:
            if temp_path.exists():
                temp_path.unlink()
