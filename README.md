# Forward Deployed Engineer – Coursework

Python, FastAPI and TypeScript exercises from the Forward Deployed Engineer (FDE) course, by Bhanu Prakash C N.

The work moves from Python basics (day 1) to reading CSV files, calling APIs and building REST APIs with FastAPI that store their data in CSV files (day 2), validating data with Pydantic and splitting an API into layers (day 3), and then to storing that data in a PostgreSQL database (day 4). Day 5 starts TypeScript, using patient records as the example data.

## Project structure

```
day1/                     Python basics
day2/                     CSV files, exceptions, HTTP requests and FastAPI
  data/                   Sample CSV data (invoices, enrollments, inventory)
  activity_1/             Course Enrollment Management API (complete app)
  activity_2/             Inventory Management API (complete app)
  hmwrk_*.py              Homework: one endpoint per file
  Classroom_Assignment_*  In-class exercises
day3/                     JSON files, Pydantic validation and layered APIs
  data/                   Sample invoice data (JSON and CSV, including deliberately bad data)
  service_api_*/          APIs with the business rules moved into service.py
  invoice*_api_*/         APIs split into main, service and repository layers
  ANSWERS.md              Answers to the questions about the layered design
day4/                     Layered invoice API, then PostgreSQL
  data/                   Sample invoice data (JSON)
  *.py                    Invoice API that stores invoices in a JSON file
  db/                     Scripts that connect to PostgreSQL and work with the invoices table
  pg/                     The same invoice API, storing invoices in PostgreSQL
  expenses_api/           Expense claims API on PostgreSQL, loaded from a CSV file
day5/                     TypeScript basics with patient data
  src/                    Assignment 1 source (variables and patient objects)
  Classroom_Assignment_1/ Assignment 1 compiled to JavaScript
  Classroom_Assignment_2/ Assignment 2: patient records with functions, loops and switch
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
- Status must be `Active`, `Completed` or `Cancelled` (otherwise 400).
- An enrollment can be `Completed` only when the full course fee is paid (otherwise 400).
- `Completed` and `Cancelled` are final: PUT or PATCH on such an enrollment returns 409.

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

## Day 3: JSON, Pydantic and layered APIs

### Scripts

| File | Topic |
|---|---|
| `Classroom_Assignment_1.py` | Converting the invoice CSV to JSON, reading it in reverse, and seeing the errors bad values cause |
| `Classroom_Assignment_2.py` | A Pydantic model for a product listing, tested against good and bad data (negative, zero, missing and out-of-range values) |
| `bad_data.py` | How the Pydantic `Invoice` model rejects bad invoices, such as a negative amount or `"five lakh"` |
| `pyndatic_model.py` | A nested model: an `Invoice` with an `Address` |

### Business rules in a service layer

Each of these apps moves the business rules out of `main.py` into `service.py`, so the endpoint only handles the request and the response.

| Folder | Endpoint | What it does |
|---|---|---|
| `service_api_get/` | `POST /approve-invoice/` | Returns an invoice's approval: `STANDARD`, `MANAGER_REVIEW` or `FINANCE_REVIEW` |
| `service_api_get_address/` | `GET /invoices/{invoice_id}/address` | Returns an invoice's address: 400 for a badly formed ID, 404 if not found, 500 if the stored address is invalid |
| `service_api_create_invoice/` | `POST /invoices` | Creates an invoice with an address: 201, 409 for a duplicate ID, 400 if a rule is broken |

The address apps use `data/address_invoice.json` and check that IDs look like `INV-101`, states are two capital letters and ZIP codes are five digits. A new invoice must start as `PENDING`.

### Layered invoice APIs

These apps split the API into three layers:

- `main.py` (the waiter) handles requests and responses, and never opens a file.
- `service.py` (the chef) holds the business rules, with no file access and no FastAPI.
- `repository.py` (the storekeeper) is the only file that reads and writes `data/newinvoices.json`.

| Folder | Endpoints |
|---|---|
| `invoices_api_get/` | `GET /invoices`: every invoice with its approval |
| `invoice_api_get/` | `GET /invoices`, optionally filtered with `?approval=`; `GET /summary`: number of invoices per approval; `GET /invoices/{invoice_id}`: just the approval as plain text |
| `invoices_api_create/` | `POST /invoices`: 201, or 409 for a duplicate ID. New invoices always start as `PENDING` |
| `invoice_api_delete/` | All of the above plus `DELETE /invoices/{invoice_id}`: 200, or 404 if not found |

Approval rules, checked in order:

| Rule | Approval |
|---|---|
| No vendor | `INVALID` |
| Amount above 100,000 | `FINANCE_REVIEW` |
| Amount 25,000 or more | `MANAGER_REVIEW` |
| Anything else | `STANDARD` |

[`ANSWERS.md`](day3/ANSWERS.md) explains the design: why `main.py` never opens files, why only `repository.py` would change if the JSON file became a database, and why the missing-vendor rule belongs in `service.py` rather than the model.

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

### Expenses API (`expenses_api/`)

A layered API for employee expense claims. The data starts as a CSV file, is cleaned into JSON, then loaded into PostgreSQL:

```
data/expenses.csv  --load_csv.py-->  data/expenses.json  --seed_db.py-->  expenses table
```

| File | Role |
|---|---|
| `load_csv.py` | Reads `expenses.csv` and writes the clean rows to `expenses.json`, skipping a row whose amount isn't a number, isn't above 0, or whose ID is a duplicate |
| `seed_db.py` | Clears the `expenses` table and inserts every row from `expenses.json` in one transaction, so running it twice leaves no duplicates |
| `main.py` | FastAPI endpoints, with no SQL or business rules |
| `service.py` | Business rules: each claim's approval and the summary totals |
| `repository.py` | The only file that runs SQL, always with `%s` placeholders |
| `database.py` | Opens the PostgreSQL connection, reading `DATABASE_URL` from `.env` |
| `models.py` | Pydantic models; `amount` must be above 0 |
| `data/schema.sql` | Creates the `expenses` table |
| `ANSWERS.md` | Verification of each step, run against the database |

Endpoints:

| Method | Path | What it does |
|---|---|---|
| GET | `/expenses` | Every claim with its approval |
| GET | `/expenses/{id}` | One claim, or 404 |
| POST | `/expenses` | Adds a claim, or 400 if the ID already exists |
| DELETE | `/expenses/{id}` | Deletes a claim, or 404 |
| GET | `/summary` | Total claims and amount, the count for each approval, and the total for each category |

Approval rules (the first that matches wins). They differ from the invoice rules above:

| Rule (checked in order) | Approval |
|---|---|
| No employee name | `INVALID` |
| Amount above 50,000 | `FINANCE_REVIEW` |
| Amount 10,000 or more | `MANAGER_REVIEW` |
| Category `EQUIPMENT` and amount 5,000 or more | `MANAGER_REVIEW` |
| Anything else | `AUTO_APPROVE` |

## Day 5: TypeScript basics

Day 5 is a Node.js project. TypeScript is compiled with `tsc` and the JavaScript output is run with Node.

### Assignment 1 (`src/`)

| File | Topic |
|---|---|
| `variables.ts` | Typed variables for patient data (`string`, `number`, `boolean`, `null`), printing `typeof` for each |
| `patients.ts` | `Patient` and `Address` interfaces, a single patient object and an array of patients printed as a table |

The compiled JavaScript is also kept in `Classroom_Assignment_1/`.

### Assignment 2: patient records (`Classroom_Assignment_2/`)

[`patientRecords.ts`](day5/Classroom_Assignment_2/patientRecords.ts) manages a list of patients:

| Part | What it does |
|---|---|
| Interfaces | `Patient` has `patientId`, `name`, `age` and a nested `medicalHistory` with `type` (string), `fromWhen` (Date) and `familyHistory` (boolean) |
| `addPatient()` | Adds a patient to the array, skipping a duplicate ID |
| `displayPatients()` | Prints every patient with a `for` loop, and uses `if` to flag anyone over 60 as a senior citizen |
| `categorizePatients()` | Uses `switch` to group patients under Diabetes, Hypertension, None or Other |
| `addPatientsInteractively()` | Optional: a `while` loop that asks for patients one at a time until you answer "n", rejecting a missing name, a non-whole-number age or a bad date |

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

   Day 3 apps are started from their own folder, for example:

   ```powershell
   cd day3\invoice_api_delete
   uvicorn main:app --reload
   ```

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

   e. To run the expenses API, create an `expensedb` database and its table, copy `.env.example` to `.env` and put your password in it, then load the data and start the API:

      ```powershell
      cd day4\expenses_api
      psql -U postgres -c "CREATE DATABASE expensedb"
      psql -U postgres -d expensedb -f data/schema.sql
      copy .env.example .env      # then put your password in .env
      python load_csv.py
      python seed_db.py
      uvicorn main:app --reload
      ```

5. Day 5 needs [Node.js](https://nodejs.org/). Install the packages once, then run an assignment from the `day5` folder:

   ```powershell
   cd day5
   npm install
   npm start                              # Assignment 1: variables and patients
   npm run assignment2                    # Assignment 2 with sample patients
   npm run assignment2 -- --interactive   # Assignment 2, adding your own patients first
   ```

## Tech stack

- Python 3
- [FastAPI](https://fastapi.tiangolo.com/) and Pydantic for the APIs
- Uvicorn as the server
- Requests for calling external APIs
- PostgreSQL, with psycopg 3 as the Python driver
- python-dotenv for reading settings from `.env` files
- TypeScript on Node.js (day 5)
