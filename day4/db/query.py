import os
from dotenv import load_dotenv
import psycopg

# Load environment variables from .env file
load_dotenv()
database_url = os.getenv("DATABASE_URL")
print(database_url)  # Print the database URL to verify it's loaded

with psycopg.connect(database_url) as conn:
    with conn.cursor() as cursor:
        cursor.execute("SELECT * from invoices")
        rows = cursor.fetchall()

for row in rows:
    print(row)
