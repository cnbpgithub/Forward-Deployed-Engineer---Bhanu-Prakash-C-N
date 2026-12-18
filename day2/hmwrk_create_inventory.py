#-----------------------------------------------------------------------------
""" Activity 2: Inventory Management

POST /products
Add a product and write it to inventory.csv.
Generate a unique product_id on the server.
Input example:
{"product_name":"Webcam","category":"Accessories","unit_price":2200,"quantity":10,"reorder_level":3}
Return 201 Created with the complete new record.
Return 409 Conflict for a duplicate product_name.

Business rules checked here:
  1. product_name and category cannot be empty.
  2. product_name must be unique (case-insensitive).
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


# Shape of the request body: FastAPI checks the input against this model
# and returns 422 automatically if a field is missing or has the wrong type
# (for example quantity = 2.5 is rejected because it must be an int)
class ProductCreate(BaseModel):
    product_name: str
    category: str
    unit_price: float
    quantity: int
    reorder_level: int


# Create a POST endpoint that returns 201 Created on success
@app.post("/products", status_code=201)
def create_product(new_product: ProductCreate):

    # Step 1: check the business rules on the input (422 if any rule fails)
    validate_product(new_product)

    # Step 2: read all rows from the CSV file
    products = read_csv_file(file_path)

    # Step 3: if the product_name already exists (ignoring case), return 409 (rule 2)
    for product in products:
        if product['product_name'].strip().lower() == new_product.product_name.strip().lower():
            raise HTTPException(status_code=409, detail=f"Product {new_product.product_name} already exists")

    # Step 4: generate the next product_id (highest existing id + 1)
    next_id = 201
    for product in products:
        if int(product['product_id']) >= next_id:
            next_id = int(product['product_id']) + 1

    # Step 5: build the complete record
    record = {
        'product_id': str(next_id),
        'product_name': new_product.product_name.strip(),
        'category': new_product.category.strip(),
        'unit_price': format_price(new_product.unit_price),
        'quantity': str(new_product.quantity),
        'reorder_level': str(new_product.reorder_level),
    }

    # Step 6: save the record to the CSV file and return it
    append_csv_row(file_path, record)
    return record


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


# Function to add one row to the end of the CSV file
def append_csv_row(file_path, row):
    # If the file does not end with a newline, add one first,
    # otherwise the new row would be joined onto the last line
    with open(file_path, mode='rb') as file:
        content = file.read()
    needs_newline = len(content) > 0 and not content.endswith(b'\n')

    # newline='' stops Windows from writing blank lines between rows
    with open(file_path, mode='a', newline='') as file:
        if needs_newline:
            file.write('\n')
        csv_writer = csv.DictWriter(file, fieldnames=fieldnames)
        csv_writer.writerow(row)
