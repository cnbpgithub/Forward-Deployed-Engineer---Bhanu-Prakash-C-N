invoices = [{
    "Customer": "Bhanu Prakash C N",
    "amount": 30000,
    "status": "Unpaid",
    "due_date": "2024-06-30",
   },
   {
       "Customer": "John Doe",
       "amount": 15000,
         "status": "Paid",
       "due_date": "2024-07-30"
   },
   {
        "Customer": "Jane Smith",
        "amount": 20000,
        "status": "Unpaid",
        "due_date": "2024-08-15"
    }    

]

for invoice in invoices:
    print("Invoice Details:")
    print(f"Customer: {invoice['Customer']}")
    print(f"Amount: {invoice['amount']}")
    print(f"Status: {invoice['status']}")
    print(f"Due Date: {invoice['due_date']}")
    print("-------------------------")

    