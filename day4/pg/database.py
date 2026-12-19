# database connection - the only file that knows how to reach PostgreSQL

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

# Load environment variables from the .env file in this folder
load_dotenv(Path(__file__).parent / ".env")
database_url = os.getenv("DATABASE_URL")


def get_connection():
    # open and return a new connection to the database
    return psycopg.connect(database_url)
