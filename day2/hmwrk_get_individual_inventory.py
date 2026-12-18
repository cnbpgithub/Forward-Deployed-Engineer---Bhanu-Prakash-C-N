#-----------------------------------------------------------------------------
""" Activity 2: Inventory Management

GET /products/{product_id}
Return the requested product.
Return 200 with the product if found, else 404 with message in detail.
Example: GET /products/201 """
#-----------------------------------------------------------------------------

from fastapi import FastAPI, HTTPException
import csv

app = FastAPI()

file_path = 'data/inventory.csv'


# Create a GET endpoint that takes product_id as a path parameter
@app.get("/products/{product_id}")
def get_product(product_id: str):

    # Step 1: read all rows from the CSV file
    products = read_csv_file(file_path)

    # Step 2: go through each row and return the one whose id matches
    for product in products:
        if product['product_id'].strip() == product_id.strip():
            return product

    # Step 3: if no row matched, return 404
    raise HTTPException(status_code=404, detail=f"Product {product_id} not found")


# Function to read the CSV file and return the products as a list of dictionaries
def read_csv_file(file_path):
    products = []
    with open(file_path, mode='r') as file:
        csv_reader = csv.DictReader(file)
        for row in csv_reader:
            products.append(row)
    return products
