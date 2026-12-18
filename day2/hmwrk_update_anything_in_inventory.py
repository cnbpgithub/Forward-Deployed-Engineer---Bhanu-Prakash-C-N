#-----------------------------------------------------------------------------
""" Activity 2: Inventory Management

PUT /products/{product_id}
Replace all editable product fields: product_name, category, unit_price, quantity, reorder_level.
Preserve product_id. All fields are mandatory.
Example:
{"product_name":"Webcam HD","category":"Accessories","unit_price":2499.50,"quantity":12,"reorder_level":4}
Return 200 OK, or 404 if missing.

Business rules checked here:
  1. product_name and category cannot be empty.
  2. product_name must be unique (case-insensitive) - 409 if another product has it.
  3. unit_price must be greater than zero, with at most two decimal places.
  4. quantity must be a non-negative integer.
  5. reorder_level must be a non-negative integer. """
#-----------------------------------------------------------------------------

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import csv

app = FastAPI()

file_path = 'data/inventory.csv'

# Column order of the CSV file (same as the header row)
fieldnames = ['product_id', 'product_name', 'category', 'unit_price', 'quantity', 'reorder_level']


# Shape of the request body: all five fields are required.
# FastAPI returns 422 automatically if a field is missing or has the wrong type
# (for example quantity = 2.5 is rejected because it must be an int)
class ProductUpdate(BaseModel):
    product_name: str
    category: str
    unit_price: float
    quantity: int
    reorder_level: int


# Create a PUT endpoint that takes product_id as a path parameter
@app.put("/products/{product_id}")
def update_product(product_id: str, updated: ProductUpdate):

    # Step 1: read all rows from the CSV file
    products = read_csv_file(file_path)

    # Step 2: find the product with this id
    found = None
    for product in products:
        if product['product_id'] == product_id:
            found = product

    # Step 3: if no row matched, return 404
    if found is None:
        raise HTTPException(status_code=404, detail=f"Product {product_id} not found")

    # Step 4: check the business rules on the input (422 if any rule fails)
    validate_product(updated)

    # Step 5: the product_name must not belong to another product, ignoring case (rule 2)
    for product in products:
        if product['product_id'] != product_id and product['product_name'].strip().lower() == updated.product_name.strip().lower():
            raise HTTPException(status_code=409, detail=f"Product {updated.product_name} already exists")

    # Step 6: replace the editable fields (product_id stays the same)
    found['product_name'] = updated.product_name.strip()
    found['category'] = updated.category.strip()
    found['unit_price'] = format_price(updated.unit_price)
    found['quantity'] = str(updated.quantity)
    found['reorder_level'] = str(updated.reorder_level)

    # Step 7: save all rows back to the CSV file and return the updated record
    write_csv_file(file_path, products)
    return found


# Function to check business rules 1, 3, 4 and 5 (rule 2 needs the CSV, so it is checked above)
def validate_product(product):
    # Rule 1: product_name and category cannot be empty (spaces only also counts as empty)
    if product.product_name.strip() == '':
        raise HTTPException(status_code=422, detail="product_name cannot be empty")
    if product.category.strip() == '':
        raise HTTPException(status_code=422, detail="category cannot be empty")

    # Rule 3: unit_price must be greater than zero
    if product.unit_price <= 0:
        raise HTTPException(status_code=422, detail="unit_price must be greater than zero")

    # Rule 3: unit_price can have at most two decimal places (e.g. 19.99 ok, 19.999 not ok)
    if round(product.unit_price, 2) != product.unit_price:
        raise HTTPException(status_code=422, detail="unit_price can have at most two decimal places")

    # Rule 4: quantity must not be negative
    if product.quantity < 0:
        raise HTTPException(status_code=422, detail="quantity cannot be negative")

    # Rule 5: reorder_level must not be negative
    if product.reorder_level < 0:
        raise HTTPException(status_code=422, detail="reorder_level cannot be negative")


# Function to turn the price into text for the CSV:
# 2200.0 is saved as "2200" (like the existing rows), 19.5 stays "19.5"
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
