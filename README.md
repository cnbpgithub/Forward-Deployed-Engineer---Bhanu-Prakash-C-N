# Forward Deployed Engineer – Coursework

Python and FastAPI exercises from the Forward Deployed Engineer (FDE) course, by Bhanu Prakash C N.

The work moves from Python basics (day 1) to reading CSV files, calling APIs and building REST APIs with FastAPI that store their data in CSV files (day 2).

## Project structure

```
day1/                     Python basics
day2/                     CSV files, exceptions, HTTP requests and FastAPI
  data/                   Sample CSV data (invoices, enrollments, inventory)
  activity_1/             Course Enrollment Management API (complete app)
  activity_2/             Inventory Management API (complete app)
  hmwrk_*.py              Homework: one endpoint per file
  Classroom_Assignment_*  In-class exercises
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

## Tech stack

- Python 3
- [FastAPI](https://fastapi.tiangolo.com/) and Pydantic for the APIs
- Uvicorn as the server
- Requests for calling external APIs
