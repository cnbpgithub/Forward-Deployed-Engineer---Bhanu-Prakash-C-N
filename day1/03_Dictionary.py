invoice = {
            "Customer": "Bhanu Prkash C N",
            "amount": 30000,
            "status": "Unpaid",
            "due_date": "2024-06-30"
    }
print("Invoice Details:")
print(f"Customer: {invoice['Customer']}")
print(f"Amount: {invoice['amount']}")
print(f"Status: {invoice['status']}")
print(f"Due Date: {invoice['due_date']}")

invoice["status"] = "Paid"
print("Updated Invoice Status:", invoice["status"])
