# Only business logic for approval's

# determine the approval status based on the invoice amount
def determine_approval(amount: float) -> str:
    if amount < 25000:
        return "STANDARD"
    if amount <= 100000:
        return "MANAGER_REVIEW"
    return "FINANCE_REVIEW"

# approval function that uses the determine_approval function
def approve_invoice(invoice):
    if not invoice.vendor_name:
        raise ValueError("Vendor name is required for approval.")
    return determine_approval(invoice.amount)
