import psycopg
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()
database_url = os.getenv("DATABASE_URL")
print(database_url)  # Print the database URL to verify it's loaded

conn = psycopg.connect(database_url)
print("database connected succesfully")
print(conn)
