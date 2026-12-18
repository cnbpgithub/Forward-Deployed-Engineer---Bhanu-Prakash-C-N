def read_csv(file_path):
    import csv

    data = []
    with open(file_path, mode='r', newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            data.append(row)
    return data

# 1 way of doing sum
#sum = 0
#csv_data = read_csv('data/invoices.csv')  
#for row in csv_data:
    #if(row['amount'] != ''):
        #print(row['amount'])  
        #sum += float(row['amount'])  
#print(f'Total amount: {sum}')

# another way of doing sum
sum = 0
csv_data = read_csv('data/invoices.csv')  
for row in csv_data:
    try:
        sum += float(row['amount'])  
    except ValueError:
        print(f"Invalid amount value: {row}")
print(f'Total amount: {sum}')