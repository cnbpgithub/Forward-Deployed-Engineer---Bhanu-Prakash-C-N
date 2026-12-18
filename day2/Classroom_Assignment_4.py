#-----------------------------------------------------------------------------
""" Activity 2:

Delete an existing invoice using invoice_id
return 200 status code if deleted else 404 with response message in detail """
#-----------------------------------------------------------------------------

# Generate DELETE endpoint

from fastapi import FastAPI, HTTPException
import csv

app = FastAPI()

file_path = 'data/invoices.csv'


# Create a DELETE endpoint without pydantic
@app.delete("/invoices/{invoice_id}")
def delete_invoice(invoice_id: str):

    # Step 1: read all rows from the CSV file
    with open(file_path, mode='r') as file:
        reader = csv.DictReader(file)
        invoices = list(reader)

    # Step 2: go through each row, keep the ones that don't match
    found = False
    remaining = []
    for invoice in invoices:
        if invoice['invoice_id'] == invoice_id:
            found = True
        else:
            remaining.append(invoice)

    # Step 3: if the invoice was not found, return 404
    if not found:
        raise HTTPException(status_code=404, detail=f"Invoice {invoice_id} not found")

    # Step 4: write the remaining rows back to the CSV file
    with open(file_path, mode='w', newline='') as file:
        fieldnames = ['invoice_id', 'vendor_name', 'amount', 'status']
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(remaining)

    # Step 5: return success message (200 is the default status code)
    return {"message": f"Invoice {invoice_id} deleted successfully"}
