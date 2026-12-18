invoices = [
    {"id":"INV-101" , "vendor":"ABC Ltd"       , "amount": 85000.00 },
    {"id":"INV-102" , "vendor":"XYZ Corp"      , "amount": 142500.00 },
    {"id":"INV-103" , "vendor":"ABC Ltd"       , "amount": 550000.00  },
    {"id":"INV-104" , "vendor":"Delta Limited" , "amount": 25000.00 },
    {"id":"INV-105" , "vendor":"XYZ Corp"      , "amount": 47500.00 },
    {"id":"INV-106" , "vendor":"ABC Ltd"      , "amount": 120000.00 }
]

#---------------------------------------------------------------------
# 1) Finance wants to know how much money was invoiced to each vendor.
#---------------------------------------------------------------------

sum_by_vendor = {}
for invoice in invoices:
    vendor = invoice["vendor"]
    amount = invoice["amount"]
    
    if vendor in sum_by_vendor:
        sum_by_vendor[vendor] += amount
    else:
        sum_by_vendor[vendor] = amount

print("| Vendor | Total |")
print("|-----------|--------|")
for vendor, total in sum_by_vendor.items():
    print(f"| {vendor} | {int(total)} |")

#-------------------------------------------
# 2) Find the vendor with the highest total
#-------------------------------------------

top_vendor = None
top_total = 0

for vendor, total in sum_by_vendor.items():
    if total > top_total:       # bigger than the best so far?
        top_vendor = vendor
        top_total = total

print("\nHighest total:", top_vendor, top_total , "\n")


#-------------------
# 3) Approval queue
#-------------------
escalated = []
print("| Invoice | Approver |")
print("|---------|----------|")
for invoice in invoices:
    amount = invoice["amount"]

    if amount > 500000:
        approver = "Finance Controller"
    elif amount > 100000:
        approver = "Manager"
    else:
        approver = "Standard Process"

    invoice["approver"] = approver          

    # Step 4: print id -> approver
    print(f"| {invoice['id']} | {approver} |")
    #print(f"| {vendor} | {int(total)} |")
    # Step 5: escalate anything that isn't Standard Process
    if approver != "Standard Process":
        escalated.append(invoice["id"])

print("\nEscalated:", escalated)
print("Count:", len(escalated))