#---------------------------------------------------------
""" Activity 1:

Create a new invoice with same pattern using post
Confirm the .csv is appended with new recorded
return the completed invoices including the new one  """
#---------------------------------------------------------

from fastapi import FastAPI
import csv

app = FastAPI()
invoice = {
  "invoice_id": "INV-117",
  "vendor_name": "Jane Traders",
  "amount": 45000,
  "status": "PENDING"
}

# Create a POST endpoint without pydantic
# The request body is received as a plain dict and appended to the CSV file
@app.post("/invoices")
def write_invoice(invoice: dict):
    return write_to_csv('data/invoices.csv', invoice)


def write_to_csv(file_path, invoice):
    with open(file_path, mode='a', newline='') as file:
        fieldnames = ['invoice_id', 'vendor_name', 'amount', 'status']
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writerow(invoice)
    return {"message": "Invoice written to CSV file"}

