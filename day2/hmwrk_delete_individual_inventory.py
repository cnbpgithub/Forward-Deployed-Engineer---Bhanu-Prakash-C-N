#-----------------------------------------------------------------------------
""" Activity 2: Inventory Management

DELETE /products/{product_id}
Remove a product from the CSV only when quantity = 0.
Return 204 No Content on success; 409 if stock remains; 404 if not found.

Business rule checked here:
  9. A product can be deleted only when its quantity is 0, otherwise 409 Conflict. """
#-----------------------------------------------------------------------------

from fastapi import FastAPI, HTTPException, Response
import csv

app = FastAPI()

file_path = 'data/inventory.csv'

# Column order of the CSV file (same as the header row)
fieldnames = ['product_id', 'product_name', 'category', 'unit_price', 'quantity', 'reorder_level']


# Create a DELETE endpoint that returns 204 No Content on success
@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: str):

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

    # Step 4: only a product with no stock left can be deleted (rule 9)
    # The CSV stores everything as text, so turn quantity into a number first
    quantity = int(found['quantity'])
    if quantity != 0:
        raise HTTPException(status_code=409, detail=f"Product {product_id} still has {quantity} in stock and cannot be deleted")

    # Step 5: keep every product except the one with this id
    remaining = []
    for product in products:
        if product['product_id'] != product_id:
            remaining.append(product)

    # Step 6: save the remaining rows back to the CSV file
    write_csv_file(file_path, remaining)

    # Step 7: 204 means success with an empty body
    return Response(status_code=204)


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
