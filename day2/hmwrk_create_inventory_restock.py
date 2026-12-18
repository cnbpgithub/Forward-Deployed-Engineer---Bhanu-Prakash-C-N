#-----------------------------------------------------------------------------
""" Activity 2: Inventory Management

POST /products/{product_id}/restock
Input: {"quantity":10}
Add the quantity to current stock and save the result.
Return 200 OK with product_id, added_quantity, and new_quantity.

Business rule checked here:
  8. A restock adds a positive integer quantity; it never replaces the existing quantity.
     - quantity 0 or negative -> 422 """
#-----------------------------------------------------------------------------

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import csv

app = FastAPI()

file_path = 'data/inventory.csv'

# Column order of the CSV file (same as the header row)
fieldnames = ['product_id', 'product_name', 'category', 'unit_price', 'quantity', 'reorder_level']


# Shape of the request body
# FastAPI returns 422 automatically if quantity is missing or not a whole number
# (for example quantity = 2.5 is rejected because it must be an int)
class Restock(BaseModel):
    quantity: int


# Create a POST endpoint that takes product_id as a path parameter
@app.post("/products/{product_id}/restock")
def restock_product(product_id: str, restock: Restock):

    # Step 1: the restock quantity must be a positive integer (rule 8)
    if restock.quantity <= 0:
        raise HTTPException(status_code=422, detail="quantity must be greater than zero")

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

    # Step 5: add to the current stock - never replace it (rule 8)
    # The CSV stores everything as text, so turn quantity into a number first
    current_quantity = int(found['quantity'])
    new_quantity = current_quantity + restock.quantity

    # Step 6: save the new quantity and write all rows back to the CSV file
    found['quantity'] = str(new_quantity)
    write_csv_file(file_path, products)

    # Step 7: return the restock summary (FastAPI sends 200 OK by default)
    return {
        "product_id": product_id,
        "added_quantity": restock.quantity,
        "new_quantity": new_quantity
    }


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
