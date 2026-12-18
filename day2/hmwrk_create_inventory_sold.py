#-----------------------------------------------------------------------------
""" Activity 2: Inventory Management

POST /products/{product_id}/sell
Input: {"quantity":3}
Subtract the sold quantity from available stock and persist the new quantity.
If requested quantity exceeds available stock, return 409 Conflict and do not modify the CSV.
Return 200 OK with product_id, sold_quantity, remaining_quantity, and total_amount
(quantity sold x unit_price).

Business rule checked here:
  7. A sale needs a positive integer quantity and enough stock.
     - quantity 0 or negative -> 422
     - quantity more than the stock -> 409 (CSV is not changed) """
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
class Sale(BaseModel):
    quantity: int


# Create a POST endpoint that takes product_id as a path parameter
@app.post("/products/{product_id}/sell")
def sell_product(product_id: str, sale: Sale):

    # Step 1: the sold quantity must be a positive integer (rule 7)
    if sale.quantity <= 0:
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

    # Step 5: the CSV stores everything as text, so turn the numbers into numbers
    available = int(found['quantity'])
    unit_price = float(found['unit_price'])

    # Step 6: there must be enough stock (rule 7)
    # Return 409 before writing anything, so the CSV is not changed
    if sale.quantity > available:
        raise HTTPException(
            status_code=409,
            detail=f"Not enough stock for product {product_id}: requested {sale.quantity}, available {available}"
        )

    # Step 7: subtract the sold quantity and save all rows back to the CSV file
    remaining_quantity = available - sale.quantity
    found['quantity'] = str(remaining_quantity)
    write_csv_file(file_path, products)

    # Step 8: total amount = quantity sold x unit price (rounded to 2 decimals for money)
    total_amount = round(sale.quantity * unit_price, 2)

    # Step 9: return the sale summary (FastAPI sends 200 OK by default)
    return {
        "product_id": product_id,
        "sold_quantity": sale.quantity,
        "remaining_quantity": remaining_quantity,
        "total_amount": total_amount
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
