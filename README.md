# Forward Deployed Engineer – Coursework

Python and FastAPI exercises from the Forward Deployed Engineer (FDE) course, by Bhanu Prakash C N.

The work moves from Python basics (day 1) to reading CSV files, calling APIs and building REST APIs with FastAPI that store their data in CSV files (day 2), and then to storing that data in a PostgreSQL database (day 4).

## Project structure

```
day1/                     Python basics
day2/                     CSV files, exceptions, HTTP requests and FastAPI
  data/                   Sample CSV data (invoices, enrollments, inventory)
  activity_1/             Course Enrollment Management API (complete app)
  activity_2/             Inventory Management API (complete app)
  hmwrk_*.py              Homework: one endpoint per file
  Classroom_Assignment_*  In-class exercises
day4/                     Layered invoice API, then PostgreSQL
  data/                   Sample invoice data (JSON)
  *.py                    Invoice API that stores invoices in a JSON file
  db/                     Scripts that connect to PostgreSQL and work with the invoices table
  pg/                     The same invoice API, storing invoices in PostgreSQL
  Classroom_Assignment_*  Assignment steps
requirements.txt          Python packages needed
```

## Day 1: Python basics

| File | Topic |
|---|---|
| `01_Hello.py` | Variables and data types |
| `02_Conditions.py` | `if` / `elif` / `else` |
| `03_Dictionary.py` | Reading and updating a dictionary (an invoice) |
| `04_List.py` | Working with a list of invoices |
| `Classroom_Assignment_1.py` | Invoice reports: total per vendor, top vendor, approval queue |

## Day 2: Files, APIs and FastAPI

| File | Topic |
|---|---|
| `01_read_csv.py` | Reading a CSV file with `csv.DictReader` |
| `02_exceptions.py` | Handling bad data with `try` / `except` |
| `03_get_api.py` | Calling a public API with `requests` |
| `Classroom_Assignment_1.py` | Reading and printing records from a CSV file |
| `Classroom_Assignment_2.py` | `GET /invoices` and `GET /invoices/{invoice_id}` |
| `Classroom_Assignment_3.py` | `POST` a new invoice and append it to the CSV |
| `Classroom_Assignment_4.py` | `DELETE` an invoice, returning 404 if it doesn't exist |

### Activity 1: Course Enrollment Management API

[`day2/activity_1/main.py`](day2/activity_1/main.py) puts all the enrollment endpoints in one app. The data is stored in `enrollments.csv`.

| Method | Endpoint | What it does |
|---|---|---|
| GET | `/enrollments` | List enrollments. Filter by `course` and `status`, or search by student name with `search` |
| GET | `/enrollments/{enrollment_id}` | One enrollment, or 404 |
| POST | `/enrollments` | Create an enrollment: 201, or 409 if the email is taken |
| PUT | `/enrollments/{enrollment_id}` | Replace all editable fields |
| PATCH | `/enrollments/{enrollment_id}` | Change only the fields sent |
| DELETE | `/enrollments/{enrollment_id}` | Remove an enrollment: 204, or 404 |

Business rules:

- Student name, email, course and status cannot be empty.
- Email must be unique (case-insensitive).
- The course must be one of FastAPI (fee 10,000), Playwright (15,000) or FDE (30,000), and `fee_paid` must be between 0 and that course's fee.
- New enrollments start with status `Active`.

### Activity 2: Inventory Management API

[`day2/activity_2/main.py`](day2/activity_2/main.py) puts all the product endpoints in one app. The data is stored in `inventory.csv`.

| Method | Endpoint | What it does |
|---|---|---|
| GET | `/products` | List products. Filter by `category` and `low_stock` |
| GET | `/products/{product_id}` | One product, or 404 |
| POST | `/products` | Create a product: 201, or 409 if the name is taken |
| PUT | `/products/{product_id}` | Replace all editable fields |
| PATCH | `/products/{product_id}` | Change only the fields sent |
| DELETE | `/products/{product_id}` | Delete, only when quantity is 0 (otherwise 409) |
| POST | `/products/{product_id}/sell` | Subtract stock: 409 if there isn't enough |
| POST | `/products/{product_id}/restock` | Add stock |

Business rules:

- Product name and category cannot be empty, and the name must be unique (case-insensitive).
- Unit price must be above 0 with at most two decimal places.
- Quantity and reorder level must be whole numbers, 0 or more.
- A product is low stock when its quantity is at or below its reorder level.
- Sales and restocks need a positive whole-number quantity. A sale can't take more than what's in stock.

The `hmwrk_*.py` files contain the same endpoints for both activities, one endpoint per file. They read and write the files in `day2/data/`.

### How the CSV storage works

Both activity apps:

- Create the CSV file with its header row on startup if it is missing.
- Write nothing when a request fails validation.
- Write changes to a temporary file first and then replace the original, so a crash never leaves a half-written CSV.
- Take new IDs from a counter file (`*_counter.txt`) that only goes up, so an ID is never reused, even after the server restarts.
- Use a lock so that two requests never change the CSV at the same time.

The lock only works inside one server process. A production system would use a database such as PostgreSQL or SQLite, which handles concurrent writes with transactions.

## Day 4: Layered API and PostgreSQL

### Invoice API with layers (JSON storage)

The files directly in `day4/` split the invoice API into layers, so each file has one job:

```
main.py  -->  service.py  -->  repository.py  -->  data/invoices.json
```

| File | Job |
|---|---|
| `main.py` | FastAPI endpoints: turns requests into service calls and errors into status codes |
| `models.py` | The `Invoice` Pydantic model: `invoice_id`, `vendor_name`, `amount` (above 0), `status` (default `PENDING`) |
| `service.py` | Business rules, such as rejecting a duplicate `invoice_id` |
| `repository.py` | Reads and writes `data/invoices.json` |

| Method | Endpoint | What it does |
|---|---|---|
| GET | `/invoices` | List all invoices |
| GET | `/invoices/{invoice_id}` | One invoice, or 404 |
| POST | `/invoices` | Create an invoice: 201, or 409 if the ID is taken |
| PUT | `/invoices/{invoice_id}` | Replace an invoice: 404 if missing, 400 if the body's ID doesn't match the URL |
| DELETE | `/invoices/{invoice_id}` | Delete an invoice, or 404 |

### Working with PostgreSQL (`db/`)

These scripts use [psycopg](https://www.psycopg.org/psycopg3/) to work with an `invoices` table in a local PostgreSQL database. They read the connection string from `db/.env`.

| File | What it does |
|---|---|
| `setup.sql` | One-time setup: creates the `fde_user` login, the `fde_db` database and the `invoices` table |
| `connect.py` | Connects to the database |
| `load_invoices.py` | Loads `data/invoices.json` into the table: skips rows without a valid amount, ignores duplicate IDs and works out each invoice's approval |
| `query.py` | Prints every invoice in the table |
| `insert.py` | Inserts one new invoice into the table and `invoices.json`, with a clear message if the ID already exists |

The `invoices` table:

| Column | Type | Rule |
|---|---|---|
| `invoice_id` | VARCHAR(20) | Primary key |
| `vendor` | VARCHAR(100) | |
| `amount` | NUMERIC(12, 2) | Required, above 0 |
| `status` | VARCHAR(20) | Defaults to `PENDING` |
| `approval` | VARCHAR(30) | Required |

### Invoice API on PostgreSQL (`pg/`)

The same API as above, with the same endpoints, but invoices are stored in the PostgreSQL table instead of the JSON file:

```
main.py  -->  services.py  -->  repository.py  -->  database.py  -->  PostgreSQL
```

Only the storage layer changed: `repository.py` keeps the same five functions but runs SQL instead of reading and writing JSON, and the new `database.py` opens the connection with `get_connection()`. `main.py` and `models.py` are unchanged.

`services.py` also decides each invoice's approval when it is created or updated:

| Rule (checked in order) | Approval |
|---|---|
| No vendor | `INVALID` |
| Amount above 100,000 | `FINANCE_REVIEW` |
| Amount 25,000 or more | `MANAGER_REVIEW` |
| Anything else | `STANDARD` |

GET responses include the `approval` field. The table calls the vendor column `vendor`, and `repository.py` maps it to the model's `vendor_name`, so the API still uses `vendor_name`.

## Running the code

1. Create and activate a virtual environment, then install the packages:

   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Run a plain Python script. Day 2 scripts read from `data/`, so run them from the `day2` folder:

   ```powershell
   cd day2
   python 01_read_csv.py
   ```

3. Run one of the activity APIs:

   ```powershell
   cd day2\activity_2
   uvicorn main:app --reload
   ```

   Then open http://127.0.0.1:8000/docs to try the endpoints in your browser.

   To run a single homework or classroom file instead, start it from `day2`, for example `uvicorn hmwrk_get_products:app --reload`.

4. Day 4 needs a local PostgreSQL server.

   a. Create `day4/db/.env` and `day4/pg/.env` with your connection string. These files are not committed, because they contain a password:

      ```
      DATABASE_URL=postgresql://fde_user:<password>@localhost:5432/fde_db
      ```

   b. In `day4/db/setup.sql`, replace `CHANGE_ME` with the same password, then run it as the `postgres` superuser:

      ```powershell
      cd day4\db
      psql -U postgres -p 5432 -f setup.sql
      ```

   c. Load the sample invoices and check them:

      ```powershell
      python load_invoices.py
      python query.py
      ```

   d. Run the PostgreSQL version of the API:

      ```powershell
      cd ..\pg
      uvicorn main:app --reload
      ```

## Tech stack

- Python 3
- [FastAPI](https://fastapi.tiangolo.com/) and Pydantic for the APIs
- Uvicorn as the server
- Requests for calling external APIs
- PostgreSQL, with psycopg 3 as the Python driver
- python-dotenv for reading settings from `.env` files
