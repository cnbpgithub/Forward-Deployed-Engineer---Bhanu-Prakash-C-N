#-----------------------------------------------------------------------------
""" Activity 1: Course Enrollment Management API (all endpoints in one app)

Run from this folder:
    uvicorn main:app --reload
Docs: http://127.0.0.1:8000/docs

Endpoints
  GET    /enrollments                    list enrollments (filters: course, status, search)
  GET    /enrollments/{enrollment_id}    one enrollment, 404 if missing
  POST   /enrollments                    create an enrollment, 201 / 409 duplicate email
  PUT    /enrollments/{enrollment_id}    replace all editable fields
  PATCH  /enrollments/{enrollment_id}    change only the fields that were sent
  DELETE /enrollments/{enrollment_id}    remove an enrollment, 204 / 404

Business rules
  1. student_name, email, course and status cannot be empty.
  2. email is unique, case-insensitive (409 if taken).
  3. course must be one of the known courses in COURSE_FEES (400 otherwise).
  4. fee_paid is between 0 and the course fee (400 otherwise).
  5. A PATCH that changes course checks the existing or newly sent fee_paid
     against the NEW course fee.
  6. A new enrollment always starts with status Active.
  7. status must be one of Active, Completed or Cancelled (400 otherwise).
  8. An enrollment can be Completed only when the full course fee is paid
     (fee_paid == course fee, 400 otherwise).
  9. Completed and Cancelled are final: such an enrollment can no longer be
     changed by PUT or PATCH (409 Conflict).

CSV handling
  - The CSV is created with its header on startup if it does not exist
    (or is empty).
  - Values are read as strings and converted to int for the API response.
  - Every change rewrites the whole file with one header row, into a temporary
    file first, which then replaces the original (no half-written CSV).
  - Nothing is written when validation fails.
  - enrollment_id comes from a separate counter file that only goes up, so an
    id is never reused, even after the highest enrollment is deleted and the
    server restarts.
  - A lock makes sure two requests never read-modify-write the CSV at the same
    time. """
#-----------------------------------------------------------------------------

import csv
import os
import threading
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel


# Files live next to main.py, so the app works from any working directory
BASE_DIR = Path(__file__).parent
CSV_PATH = BASE_DIR / 'enrollments.csv'
COUNTER_PATH = BASE_DIR / 'enrollment_counter.txt'

# Column order of the CSV file (same as the header row)
fieldnames = ['enrollment_id', 'student_name', 'email', 'course', 'fee_paid', 'status']

# First id used when there are no enrollments and no counter exists yet
FIRST_ID = 101

# Full fee of each course. fee_paid must not be more than the course fee.
COURSE_FEES = {
    'FastAPI': 10000,
    'Playwright': 15000,
    'FDE': 30000,
}

# Every status an enrollment can have (rule 7)
STATUSES = ['Active', 'Completed', 'Cancelled']

# Statuses that close an enrollment: it cannot be changed anymore (rule 9)
FINAL_STATUSES = ['Completed', 'Cancelled']

# One lock for every CSV read and write.
# RLock (re-entrant) lets an endpoint hold the lock for its whole
# read-modify-write while the helpers below take it again inside.
csv_lock = threading.RLock()


# On startup: create the CSV and the id counter if they are missing
@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_csv_exists()
    ensure_counter_exists()
    yield


app = FastAPI(title="Course Enrollment Management API", lifespan=lifespan)


#-----------------------------------------------------------------------------
# Request body models
# FastAPI returns 422 automatically if a field is missing or has the wrong
# type (for example fee_paid = "abc" is rejected because it must be an int)
#-----------------------------------------------------------------------------

# POST: status is not sent, a new enrollment always starts as Active (rule 6)
class EnrollmentCreate(BaseModel):
    student_name: str
    email: str
    course: str
    fee_paid: int


# PUT: all five editable fields are required
class EnrollmentUpdate(BaseModel):
    student_name: str
    email: str
    course: str
    fee_paid: int
    status: str


# PATCH: every field is optional, only the sent ones change
class EnrollmentPatch(BaseModel):
    student_name: Optional[str] = None
    email: Optional[str] = None
    course: Optional[str] = None
    fee_paid: Optional[int] = None
    status: Optional[str] = None


#-----------------------------------------------------------------------------
# GET /enrollments
#-----------------------------------------------------------------------------
@app.get("/enrollments")
def get_enrollments(course: Optional[str] = None, status: Optional[str] = None, search: Optional[str] = None):

    # Step 1: read all rows from the CSV file
    enrollments = read_csv_file()

    # Step 2: apply each filter only if it was given (AND logic)
    result = []
    for enrollment in enrollments:

        # course filter: exact match, ignoring case
        if course and enrollment['course'].strip().lower() != course.strip().lower():
            continue

        # status filter: exact match, ignoring case
        if status and enrollment['status'].strip().lower() != status.strip().lower():
            continue

        # search filter: partial match on student_name, ignoring case
        if search and search.strip().lower() not in enrollment['student_name'].lower():
            continue

        result.append(to_response(enrollment))

    # Step 3: return the matching enrollments (empty list if none match)
    return result


#-----------------------------------------------------------------------------
# GET /enrollments/{enrollment_id}
#-----------------------------------------------------------------------------
@app.get("/enrollments/{enrollment_id}")
def get_enrollment(enrollment_id: int):
    enrollments = read_csv_file()
    found = find_enrollment(enrollments, enrollment_id)
    return to_response(found)


#-----------------------------------------------------------------------------
# POST /enrollments
#-----------------------------------------------------------------------------
@app.post("/enrollments", status_code=201)
def create_enrollment(new_enrollment: EnrollmentCreate):

    # Step 1: check rules 1, 3, 4 on the input (422 / 400 if any rule fails)
    fields = new_enrollment.model_dump()
    validate_fields(fields)
    course = check_course_and_fee(fields['course'], fields['fee_paid'])

    with csv_lock:
        # Step 2: read all rows from the CSV file
        enrollments = read_csv_file()

        # Step 3: the email must not already be enrolled (rule 2)
        check_email_is_free(enrollments, new_enrollment.email)

        # Step 4: build the complete record with a new, never-used id
        # (new enrollments start as Active - rule 6)
        record = {
            'enrollment_id': str(next_enrollment_id(enrollments)),
            'student_name': new_enrollment.student_name.strip(),
            'email': new_enrollment.email.strip(),
            'course': course,
            'fee_paid': str(new_enrollment.fee_paid),
            'status': 'Active',
        }

        # Step 5: rewrite the CSV with the new row at the end and return it
        enrollments.append(record)
        write_csv_file(enrollments)

    return to_response(record)


#-----------------------------------------------------------------------------
# PUT /enrollments/{enrollment_id}
#-----------------------------------------------------------------------------
@app.put("/enrollments/{enrollment_id}")
def update_enrollment(enrollment_id: int, updated: EnrollmentUpdate):

    with csv_lock:
        # Step 1: find the enrollment (404 if missing)
        enrollments = read_csv_file()
        found = find_enrollment(enrollments, enrollment_id)

        # Step 2: a Completed or Cancelled enrollment cannot be changed (rule 9)
        check_not_closed(found)

        # Step 3: check the business rules (422 / 400 / 409)
        validate_fields(updated.model_dump())
        course = check_course_and_fee(updated.course, updated.fee_paid)
        status = check_status(updated.status)
        check_completed_fee(status, course, updated.fee_paid)
        check_email_is_free(enrollments, updated.email, ignore_id=enrollment_id)

        # Step 4: replace every editable field (enrollment_id stays the same)
        found['student_name'] = updated.student_name.strip()
        found['email'] = updated.email.strip()
        found['course'] = course
        found['fee_paid'] = str(updated.fee_paid)
        found['status'] = status

        # Step 5: save and return the updated record
        write_csv_file(enrollments)

    return to_response(found)


#-----------------------------------------------------------------------------
# PATCH /enrollments/{enrollment_id}
#-----------------------------------------------------------------------------
@app.patch("/enrollments/{enrollment_id}")
def patch_enrollment(enrollment_id: int, patch: EnrollmentPatch):

    # Step 1: keep only the fields the client actually sent
    changes = patch.model_dump(exclude_unset=True)

    with csv_lock:
        # Step 2: find the enrollment (404 if missing)
        enrollments = read_csv_file()
        found = find_enrollment(enrollments, enrollment_id)

        # Step 3: a Completed or Cancelled enrollment cannot be changed (rule 9)
        check_not_closed(found)

        # Step 4: check the business rules on the sent fields (422 / 409)
        validate_fields(changes)
        if 'email' in changes:
            check_email_is_free(enrollments, changes['email'], ignore_id=enrollment_id)

        # Step 5: fee_paid must fit the course fee (rules 3, 4, 5).
        # Use the new value if it was sent, otherwise the existing value,
        # so a course change is checked against the NEW course fee.
        final_course = changes.get('course', found['course'])
        final_fee_paid = changes.get('fee_paid', int(found['fee_paid']))
        course = check_course_and_fee(final_course, final_fee_paid)

        # Step 6: status rules (rules 7, 8), again with the final values,
        # so {"status": "Completed"} alone is checked against the saved fee_paid
        final_status = check_status(changes.get('status', found['status']))
        check_completed_fee(final_status, course, final_fee_paid)

        # Step 7: update only the fields that were sent
        if 'student_name' in changes:
            found['student_name'] = changes['student_name'].strip()
        if 'email' in changes:
            found['email'] = changes['email'].strip()
        if 'course' in changes:
            found['course'] = course
        if 'fee_paid' in changes:
            found['fee_paid'] = str(changes['fee_paid'])
        if 'status' in changes:
            found['status'] = final_status

        # Step 8: save and return the updated record
        write_csv_file(enrollments)

    return to_response(found)


#-----------------------------------------------------------------------------
# DELETE /enrollments/{enrollment_id}
#-----------------------------------------------------------------------------
@app.delete("/enrollments/{enrollment_id}", status_code=204)
def delete_enrollment(enrollment_id: int):

    with csv_lock:
        # Step 1: find the enrollment (404 if missing)
        enrollments = read_csv_file()
        find_enrollment(enrollments, enrollment_id)

        # Step 2: keep every other enrollment and save
        remaining = [e for e in enrollments if int(e['enrollment_id']) != enrollment_id]
        write_csv_file(remaining)

    # Step 3: 204 means success with an empty body
    return Response(status_code=204)


#-----------------------------------------------------------------------------
# Business-rule helpers
#-----------------------------------------------------------------------------

# Return the row with this id, or raise 404
def find_enrollment(enrollments, enrollment_id):
    for enrollment in enrollments:
        if int(enrollment['enrollment_id']) == enrollment_id:
            return enrollment
    raise HTTPException(status_code=404, detail=f"Enrollment {enrollment_id} not found")


# Rule 2: no other enrollment may have this email (ignoring case and spaces)
def check_email_is_free(enrollments, email, ignore_id=None):
    for enrollment in enrollments:
        if ignore_id is not None and int(enrollment['enrollment_id']) == ignore_id:
            continue
        if enrollment['email'].strip().lower() == email.strip().lower():
            raise HTTPException(status_code=409, detail=f"Email {email} is already enrolled")


# Rule 1 on whichever fields are present in the dict
# (POST/PUT pass all fields, PATCH passes only the sent ones)
def validate_fields(fields):
    # A field sent as null would blank out the value, so it is not allowed
    for field, value in fields.items():
        if value is None:
            raise HTTPException(status_code=422, detail=f"{field} cannot be null")

    # Rule 1: text fields cannot be empty (spaces only counts as empty)
    for field in ['student_name', 'email', 'course', 'status']:
        if field in fields and fields[field].strip() == '':
            raise HTTPException(status_code=422, detail=f"{field} cannot be empty")


# Rules 3 and 4: the course must exist and fee_paid must be between 0 and its fee.
# Returns the course name as written in COURSE_FEES, so "fastapi" is saved as "FastAPI".
def check_course_and_fee(course, fee_paid):
    course_name = None
    for known in COURSE_FEES:
        if known.lower() == course.strip().lower():
            course_name = known

    if course_name is None:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown course {course}. Known courses: {', '.join(COURSE_FEES)}"
        )

    course_fee = COURSE_FEES[course_name]
    if fee_paid < 0 or fee_paid > course_fee:
        raise HTTPException(
            status_code=400,
            detail=f"fee_paid {fee_paid} must be between 0 and the {course_name} course fee {course_fee}"
        )

    return course_name


# Rule 7: status must be one of STATUSES.
# Returns the status as written in STATUSES, so "completed" is saved as "Completed".
def check_status(status):
    for known in STATUSES:
        if known.lower() == status.strip().lower():
            return known

    raise HTTPException(
        status_code=400,
        detail=f"Unknown status {status}. Allowed statuses: {', '.join(STATUSES)}"
    )


# Rule 8: Completed only when the full course fee is paid
def check_completed_fee(status, course, fee_paid):
    course_fee = COURSE_FEES[course]
    if status == 'Completed' and fee_paid != course_fee:
        raise HTTPException(
            status_code=400,
            detail=f"Enrollment can be Completed only when the full {course} fee {course_fee} is paid (fee_paid is {fee_paid})"
        )


# Rule 9: a Completed or Cancelled enrollment is closed and cannot be changed
def check_not_closed(enrollment):
    # compare ignoring case, in case a row was typed into the CSV by hand
    final_statuses = [status.lower() for status in FINAL_STATUSES]
    if enrollment['status'].strip().lower() in final_statuses:
        raise HTTPException(
            status_code=409,
            detail=f"Enrollment {enrollment['enrollment_id']} is {enrollment['status']} and cannot be changed"
        )


# Convert a CSV row (all strings) into proper Python types for the API response
def to_response(row):
    return {
        'enrollment_id': int(row['enrollment_id']),
        'student_name': row['student_name'],
        'email': row['email'],
        'course': row['course'],
        'fee_paid': int(row['fee_paid']),
        'status': row['status'],
    }


#-----------------------------------------------------------------------------
# CSV and id-counter helpers
#-----------------------------------------------------------------------------

# Create the CSV with only the header row if it does not exist yet (or is empty)
def ensure_csv_exists():
    with csv_lock:
        if not CSV_PATH.exists() or CSV_PATH.stat().st_size == 0:
            write_csv_file([])


# Create the counter file if it does not exist yet, starting from the
# highest id already in the CSV (so existing ids are never handed out again)
def ensure_counter_exists():
    with csv_lock:
        if not COUNTER_PATH.exists():
            highest = max((int(e['enrollment_id']) for e in read_csv_file()), default=FIRST_ID - 1)
            write_counter(highest)


# Give out the next id and remember it in the counter file.
# max() with the CSV protects against a counter file that is behind
# (for example if someone added rows to the CSV by hand).
def next_enrollment_id(enrollments):
    last_used = read_counter()
    highest_in_csv = max((int(e['enrollment_id']) for e in enrollments), default=FIRST_ID - 1)
    new_id = max(last_used, highest_in_csv) + 1
    write_counter(new_id)
    return new_id


def read_counter():
    if not COUNTER_PATH.exists():
        return FIRST_ID - 1
    return int(COUNTER_PATH.read_text().strip())


def write_counter(value):
    replace_file_safely(COUNTER_PATH, lambda file: file.write(str(value)))


# Read the CSV file and return the enrollments as a list of dictionaries (all strings)
def read_csv_file():
    with csv_lock:
        with open(CSV_PATH, mode='r', newline='') as file:
            return list(csv.DictReader(file))


# Rewrite the whole CSV: one header row, then every enrollment in header order
def write_csv_file(enrollments):
    def write_rows(file):
        csv_writer = csv.DictWriter(file, fieldnames=fieldnames)
        csv_writer.writeheader()
        csv_writer.writerows(enrollments)

    replace_file_safely(CSV_PATH, write_rows)


# Write to a temporary file first, then swap it in with os.replace.
# If anything fails while writing, the original file is left untouched.
def replace_file_safely(path, write_function):
    temp_path = path.with_name(path.name + '.tmp')
    with csv_lock:
        try:
            # newline='' stops Windows from writing blank lines between rows
            with open(temp_path, mode='w', newline='') as file:
                write_function(file)
            os.replace(temp_path, path)
        finally:
            if temp_path.exists():
                temp_path.unlink()
