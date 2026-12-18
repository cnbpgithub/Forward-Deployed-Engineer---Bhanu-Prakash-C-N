#-----------------------------------------------------------------------------------------------
# 1) write a function to read from csv (using relative path) and print all the records from csv.
#-----------------------------------------------------------------------------------------------

import csv
def read_csv(file_path):
    
    data = []
    with open(file_path, mode="r", newline="") as file:
        reader = csv.DictReader(file)   
        for row in reader:
            data.append(row)
    return data

csv_data = read_csv("data/invoices.csv")
for row in csv_data:
    print(row)



#------------------------------------------------------------------------------
# 2) write a function to read from csv only those 
# records with amount > 50000 and from vendor having character 's' in the name 
# sum the amount and return it
# handle the try except to avoid any blank or invalid values
# print the sum outside the function.
#-------------------------------------------------------------------------------

def sum_filtered_amounts(file_path):
    total = 0
    with open(file_path, mode="r", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                amount = float(row["amount"])   
                vendor = row["vendor_name"].strip()
            except (ValueError, TypeError, KeyError, AttributeError):
                continue                        

            if amount > 50000 and "s" in vendor.lower():
                total += amount
    return total

filtered_sum = sum_filtered_amounts("data/invoices.csv")
print(f"Sum of filtered amounts: {filtered_sum}")

#-----------------------------------------------------------------------------------------------
# 3) write a function to append a new record in csv
#- read all the values
#- add a new record to the existing csv file at the end
#-----------------------------------------------------------------------------------------------

#To add new record to the csv file
def csv_rows(file_path):
    data = []
    with open(file_path, mode="r", newline="") as file:
        reader = csv.DictReader(file)   
        for row in reader:
            data.append(row)
    return data

csv_data = csv_rows("data/invoices.csv")
def add_record(file_path, new_record):
    fieldnames = ["invoice_id", "vendor_name", "amount"]
    with open(file_path, mode="a", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writerow(new_record)
    csv_data.append(new_record)
    return csv_data

add_record("data/invoices.csv",{"invoice_id": "INV-115", "vendor_name": "Antony", "amount": 7000},)

def csv_new_rows(file_path):
    data = []
    with open(file_path, mode="r", newline="") as file:
        reader = csv.DictReader(file)   
        for row in reader:
            data.append(row)
    return data

csv_data = csv_new_rows("data/invoices.csv")
for invoice_data in csv_data:
    print(invoice_data)