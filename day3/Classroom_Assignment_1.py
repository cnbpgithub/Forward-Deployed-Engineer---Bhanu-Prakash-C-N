#---------------------------------------------------------------------
# 1) Convert your csv to json (skip the last row alone)
#---------------------------------------------------------------------
import csv
import json

""" def write_json_file(csv_file, json_file):
    
    with open(csv_file, 'r') as f:
        reader = csv.DictReader(f)
        data = list(reader)

    # Skip the last row
    data = data[:-1]

    with open(json_file, 'w') as f:
        json.dump(data, f, indent=4)

write_json_file('data/invoices.csv', 'data/invoices.json') """

#---------------------------------------------------------------------
# 2) read the json file in reverse order
#---------------------------------------------------------------------

""" def read_json_reverse(json_path):
    
    with open(json_path, mode="r", encoding="utf-8") as f:
        records = json.load(f)
    
    return records[::-1]

if __name__ == "__main__":
    for record in read_json_reverse("data/invoices.json"):
        print(record) """

#---------------------------------------------------------------------
# 3) change the json values in different format and confirm the error
#---------------------------------------------------------------------

def read_json(json_path):
    
    with open(json_path, mode="r", encoding="utf-8") as f:
        records = json.load(f)
    
    return records

json_data = read_json("data/invoices.json")

# To demonstrate None & Unknown error 
for record in json_data:
    try:
        print(record["invoice_id"], float(record["amount"]))
    except Exception as e:
        print(record["invoice_id"], "ERROR:", e)

# To demonstrate KeyError
print(record["in_id"])