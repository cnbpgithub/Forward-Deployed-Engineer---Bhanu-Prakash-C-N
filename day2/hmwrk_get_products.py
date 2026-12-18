#-----------------------------------------------------------------------------
""" Activity 2: Inventory Management

GET /products
Return all products.
Optional query parameters:
  - category  : exact category match, case-insensitive
  - low_stock : true or false
Example: GET /products?low_stock=true
If low_stock=false, return only products that are NOT low stock.

Business rule 6: a product is low stock when quantity <= reorder_level. """
#-----------------------------------------------------------------------------

from fastapi import FastAPI
import csv

app = FastAPI()

file_path = 'data/inventory.csv'


# Create a GET endpoint with optional query parameters (both default to None).
# FastAPI turns "true"/"false" in the URL into a Python bool for low_stock,
# and returns 422 automatically if the value is not a valid boolean
@app.get("/products")
def get_products(category: str = None, low_stock: bool = None):

    # Step 1: read all rows from the CSV file
    products = read_csv_file(file_path)

    # Step 2: apply each filter only if it was given (AND logic)
    result = []
    for product in products:

        # category filter: exact match, ignoring case
        if category and product['category'].strip().lower() != category.strip().lower():
            continue

        # low_stock filter: compare the product's low-stock state with the requested value
        # (check "is not None" so that low_stock=false is still applied)
        if low_stock is not None and is_low_stock(product) != low_stock:
            continue

        # the row passed every filter that was given
        result.append(product)

    # Step 3: return the matching products (empty list if none match)
    return result


# Business rule 6: a product is low stock when quantity <= reorder_level
def is_low_stock(product):
    return int(product['quantity']) <= int(product['reorder_level'])


# Function to read the CSV file and return the products as a list of dictionaries
def read_csv_file(file_path):
    products = []
    with open(file_path, mode='r') as file:
        csv_reader = csv.DictReader(file)
        for row in csv_reader:
            products.append(row)
    return products
