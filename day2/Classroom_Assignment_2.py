# import FastAPI and create an instance of the FastAPI class
from fastapi import FastAPI, HTTPException
app = FastAPI()

# Define a GET endpoint to retrieve invoices from a CSV file
@app.get("/invoices")
def get_invoices():
    invoices = read_csv_file("data/invoices.csv")
    return invoices

# Define a GET endpoint to retrieve a specific invoice by ID from the CSV file
@app.get("/invoices/{invoice_id}")

def get_invoice(invoice_id: str):
    all_invoices = read_csv_file("data/invoices.csv")
    for invoice in all_invoices:
        print("CSV ID:", repr(invoice.get("id")))
        csv_id = invoice.get("invoice_id", " ").strip()
        if csv_id.casefold() == invoice_id.strip().casefold():
            return invoice

    raise HTTPException(
        status_code=404,
        detail=f"Invoice {invoice_id} not found"
    )

# Create a function to read the CSV file and return the invoices as a list of dictionaries
def read_csv_file(file_path):
    import csv
    invoices = []
    with open(file_path, mode='r') as file:
        csv_reader = csv.DictReader(file)
        for row in csv_reader:
            invoices.append(row)
    return invoices