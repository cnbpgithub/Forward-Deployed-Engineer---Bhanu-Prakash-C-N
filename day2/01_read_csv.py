def read_csv(file_path):
    import csv

    data = []
    with open(file_path, mode='r', newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            if(row['amount'] != ''):
                data.append(row)
    return data

csv_data = read_csv('data/invoices.csv')  
for row in csv_data:
    print(row)
    #print(row['id'], row['vendor'], row['amount'])
    #print(row['amount'])
