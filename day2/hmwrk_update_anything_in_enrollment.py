#-----------------------------------------------------------------------------
""" Activity 1: Course Enrollment Management

PUT /enrollments/{enrollment_id}
Replace all editable fields of an existing enrollment.
Require student_name, email, course, fee_paid, and status in the body.
Preserve enrollment_id. Apply all validation and business rules.
Example:
{"student_name":"Divya R","email":"divya@example.com","course":"FastAPI","fee_paid":10000,"status":"Completed"}
Return 200 OK; 404 if the ID does not exist.

Status rules
  - status must be one of Active, Completed or Cancelled (400 otherwise).
  - Completed only when the full course fee is paid (400 otherwise).
  - Completed and Cancelled are final: the enrollment cannot be changed
    anymore (409 Conflict). """
#-----------------------------------------------------------------------------

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import csv

app = FastAPI()

file_path = 'data/enrollments.csv'

# Column order of the CSV file (same as the header row)
fieldnames = ['enrollment_id', 'student_name', 'email', 'course', 'fee_paid', 'status']

# Full fee of each course. Completed needs fee_paid equal to the course fee.
COURSE_FEES = {
    'FastAPI': 10000,
    'Playwright': 15000,
    'FDE': 30000,
}

# Every status an enrollment can have
STATUSES = ['Active', 'Completed', 'Cancelled']

# Statuses that close an enrollment: it cannot be changed anymore
FINAL_STATUSES = ['Completed', 'Cancelled']


# Shape of the request body: all five fields are required.
# FastAPI returns 422 automatically if a field is missing or has the wrong type
class EnrollmentUpdate(BaseModel):
    student_name: str
    email: str
    course: str
    fee_paid: int
    status: str


# Create a PUT endpoint that takes enrollment_id as a path parameter
@app.put("/enrollments/{enrollment_id}")
def update_enrollment(enrollment_id: str, updated: EnrollmentUpdate):

    # Step 1: read all rows from the CSV file
    enrollments = read_csv_file(file_path)

    # Step 2: find the enrollment with this id
    found = None
    for enrollment in enrollments:
        if enrollment['enrollment_id'] == enrollment_id:
            found = enrollment

    # Step 3: if no row matched, return 404
    if found is None:
        raise HTTPException(status_code=404, detail=f"Enrollment {enrollment_id} not found")

    # Step 4: status rule - a Completed or Cancelled enrollment is closed
    if found['status'] in FINAL_STATUSES:
        raise HTTPException(status_code=409, detail=f"Enrollment {enrollment_id} is {found['status']} and cannot be changed")

    # Step 5: business rule - the email must not belong to another enrollment
    for enrollment in enrollments:
        if enrollment['enrollment_id'] != enrollment_id and enrollment['email'].lower() == updated.email.lower():
            raise HTTPException(status_code=409, detail=f"Email {updated.email} is already enrolled")

    # Step 6: status rule - status must be one of the known statuses
    if updated.status not in STATUSES:
        raise HTTPException(status_code=400, detail=f"Unknown status {updated.status}. Allowed statuses: {', '.join(STATUSES)}")

    # Step 7: status rule - Completed only when the full course fee is paid
    if updated.course not in COURSE_FEES:
        raise HTTPException(status_code=400, detail=f"Unknown course {updated.course}")

    course_fee = COURSE_FEES[updated.course]
    if updated.status == 'Completed' and updated.fee_paid != course_fee:
        raise HTTPException(
            status_code=400,
            detail=f"Enrollment can be Completed only when the full {updated.course} fee {course_fee} is paid",
        )

    # Step 8: replace the editable fields (enrollment_id stays the same)
    found['student_name'] = updated.student_name
    found['email'] = updated.email
    found['course'] = updated.course
    found['fee_paid'] = str(updated.fee_paid)
    found['status'] = updated.status

    # Step 9: save all rows back to the CSV file and return the updated record
    write_csv_file(file_path, enrollments)
    return found


# Function to read the CSV file and return the enrollments as a list of dictionaries
def read_csv_file(file_path):
    enrollments = []
    with open(file_path, mode='r') as file:
        csv_reader = csv.DictReader(file)
        for row in csv_reader:
            enrollments.append(row)
    return enrollments


# Function to write all enrollments back to the CSV file
def write_csv_file(file_path, enrollments):
    # newline='' stops Windows from writing blank lines between rows
    with open(file_path, mode='w', newline='') as file:
        csv_writer = csv.DictWriter(file, fieldnames=fieldnames)
        csv_writer.writeheader()
        csv_writer.writerows(enrollments)
