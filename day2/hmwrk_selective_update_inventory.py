#-----------------------------------------------------------------------------
""" Activity 2: Inventory Management

PATCH /products/{product_id}
Update only the supplied fields.
Example: {"unit_price":2400,"reorder_level":4}
Do not overwrite fields that were not supplied.
Return 200 OK, or 404 if missing.

Business rules checked here (only on the fields that were sent):
  1. product_name and category cannot be empty.
  2. product_name must be unique (case-insensitive) - 409 if another product has it.
  3. unit_price must be greater than zero, with at most two decimal places.
  4. quantity must be a non-negative integer.
  5. reorder_level must be a non-negative integer. """
#-----------------------------------------------------------------------------

from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import csv

app = FastAPI()

file_path = 'data/inventory.csv'

# Column order of the CSV file (same as the header row)
fieldnames = ['product_id', 'product_name', 'category', 'unit_price', 'quantity', 'reorder_level']


# Shape of the request body: every field is optional, because PATCH
# only sends the fields that should change.
# FastAPI still returns 422 automatically if a field has the wrong type
# (for example quantity = 2.5 is rejected because it must be an int)
class ProductPatch(BaseModel):
    product_name: Optional[str] = None
    category: Optional[str] = None
    unit_price: Optional[float] = None
    quantity: Optional[int] = None
    reorder_level: Optional[int] = None


# Create a PATCH endpoint that takes product_id as a path parameter
@app.patch("/products/{product_id}")
def patch_product(product_id: str, patch: ProductPatch):

    # Step 1: keep only the fields the client actually sent
    # (exclude_unset=True leaves out every field that was not in the body)
    changes = patch.model_dump(exclude_unset=True)

    # Step 2: read all rows from the CSV file
    products = read_csv_file(file_path)

    # Step 3: find the product with this id
    found = None
    for product in products:
        if product['product_id'] == product_id:
            found = product

    # Step 4: if no row matched, return 404
    if found is None:
        raise HTTPException(status_code=404, detail=f"Product {product_id} not found")

    # Step 5: check the business rules on the fields that were sent (422 if any rule fails)
    validate_changes(changes)

    # Step 6: a new product_name must not belong to another product, ignoring case (rule 2)
    if 'product_name' in changes:
        for product in products:
            if product['product_id'] != product_id and product['product_name'].strip().lower() == changes['product_name'].strip().lower():
                raise HTTPException(status_code=409, detail=f"Product {changes['product_name']} already exists")

    # Step 7: update only the fields that were sent (product_id and the rest stay the same)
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

    # Step 8: save all rows back to the CSV file and return the updated record
    write_csv_file(file_path, products)
    return found


# Function to check business rules 1, 3, 4 and 5 on the sent fields only
# (rule 2 needs the CSV, so it is checked above)
def validate_changes(changes):
    # A field sent as null would blank out the value, so it is not allowed
    for field, value in changes.items():
        if value is None:
            raise HTTPException(status_code=422, detail=f"{field} cannot be null")

    # Rule 1: product_name and category cannot be empty (spaces only also counts as empty)
    if 'product_name' in changes and changes['product_name'].strip() == '':
        raise HTTPException(status_code=422, detail="product_name cannot be empty")
    if 'category' in changes and changes['category'].strip() == '':
        raise HTTPException(status_code=422, detail="category cannot be empty")

    if 'unit_price' in changes:
        # Rule 3: unit_price must be greater than zero
        if changes['unit_price'] <= 0:
            raise HTTPException(status_code=422, detail="unit_price must be greater than zero")

        # Rule 3: unit_price can have at most two decimal places (e.g. 19.99 ok, 19.999 not ok)
        if round(changes['unit_price'], 2) != changes['unit_price']:
            raise HTTPException(status_code=422, detail="unit_price can have at most two decimal places")

    # Rule 4: quantity must not be negative
    if 'quantity' in changes and changes['quantity'] < 0:
        raise HTTPException(status_code=422, detail="quantity cannot be negative")

    # Rule 5: reorder_level must not be negative
    if 'reorder_level' in changes and changes['reorder_level'] < 0:
        raise HTTPException(status_code=422, detail="reorder_level cannot be negative")


# Function to turn the price into text for the CSV:
# 2400.0 is saved as "2400" (like the existing rows), 19.5 stays "19.5"
def format_price(price):
    if price == int(price):
        return str(int(price))
    return str(price)


# Function to read the CSV file and return the products as a list of dictionaries
def read_csv_file(file_path):
    products = []
    with open(file_path, mode='r') as file:
        csv_reader = csv.DictReader(file)
        for row in csv_reader:
            products.append(row)
    return products


# Function to write all products back to the CSV file
def write_csv_file(file_path, products):
    # newline='' stops Windows from writing blank lines between rows
    with open(file_path, mode='w', newline='') as file:
        csv_writer = csv.DictWriter(file, fieldnames=fieldnames)
        csv_writer.writeheader()
        csv_writer.writerows(products)
