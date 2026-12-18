#-----------------------------------------------------------------------------
""" Activity 1: Course Enrollment Management

PATCH /enrollments/{enrollment_id}
Update only the fields provided. Unspecified fields must remain unchanged.
Example: {"fee_paid":10000,"status":"Completed"}
A patch that changes course must validate the existing or newly supplied
fee_paid against the NEW course fee.
Return 200 OK, or 404 if not found. """
#-----------------------------------------------------------------------------

from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import csv

app = FastAPI()

file_path = 'data/enrollments.csv'

# Column order of the CSV file (same as the header row)
fieldnames = ['enrollment_id', 'student_name', 'email', 'course', 'fee_paid', 'status']

# Full fee of each course. fee_paid must not be more than the course fee.
COURSE_FEES = {
    'FastAPI': 10000,
    'Playwright': 15000,
    'FDE': 30000,
}


# Shape of the request body: every field is optional, because PATCH
# only sends the fields that should change.
# FastAPI still returns 422 automatically if a field has the wrong type
class EnrollmentPatch(BaseModel):
    student_name: Optional[str] = None
    email: Optional[str] = None
    course: Optional[str] = None
    fee_paid: Optional[int] = None
    status: Optional[str] = None


# Create a PATCH endpoint that takes enrollment_id as a path parameter
@app.patch("/enrollments/{enrollment_id}")
def patch_enrollment(enrollment_id: str, patch: EnrollmentPatch):

    # Step 1: keep only the fields the client actually sent
    # (exclude_unset=True leaves out every field that was not in the body)
    changes = patch.model_dump(exclude_unset=True)

    # Step 2: read all rows from the CSV file
    enrollments = read_csv_file(file_path)

    # Step 3: find the enrollment with this id
    found = None
    for enrollment in enrollments:
        if enrollment['enrollment_id'] == enrollment_id:
            found = enrollment

    # Step 4: if no row matched, return 404
    if found is None:
        raise HTTPException(status_code=404, detail=f"Enrollment {enrollment_id} not found")

    # Step 5: business rule - a new email must not belong to another enrollment
    if 'email' in changes:
        for enrollment in enrollments:
            if enrollment['enrollment_id'] != enrollment_id and enrollment['email'].lower() == changes['email'].lower():
                raise HTTPException(status_code=409, detail=f"Email {changes['email']} is already enrolled")

    # Step 6: business rule - fee_paid must fit the course fee.
    # Use the new value if it was sent, otherwise the existing value,
    # so a course change is checked against the NEW course fee.
    final_course = changes.get('course', found['course'])
    final_fee_paid = changes.get('fee_paid', int(found['fee_paid']))

    if final_course not in COURSE_FEES:
        raise HTTPException(status_code=400, detail=f"Unknown course {final_course}")

    course_fee = COURSE_FEES[final_course]
    if final_fee_paid < 0 or final_fee_paid > course_fee:
        raise HTTPException(
            status_code=400,
            detail=f"fee_paid {final_fee_paid} must be between 0 and the {final_course} course fee {course_fee}",
        )

    # Step 7: update only the fields that were sent (enrollment_id stays the same)
    for field, value in changes.items():
        found[field] = str(value)

    # Step 8: save all rows back to the CSV file and return the updated record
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
