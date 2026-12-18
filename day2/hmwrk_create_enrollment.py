#-----------------------------------------------------------------------------
""" Activity 1: Course Enrollment Management

POST /enrollments
Create a new enrollment and save it to enrollments.csv.
Generate a unique enrollment_id on the server.
Input example:
{"student_name":"Divya","email":"divya@example.com","course":"FastAPI","fee_paid":5000}
Return 201 Created with the complete new record.
Return 409 Conflict for a duplicate email. """
#-----------------------------------------------------------------------------

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import csv

app = FastAPI()

file_path = 'data/enrollments.csv'

# Column order of the CSV file (same as the header row)
fieldnames = ['enrollment_id', 'student_name', 'email', 'course', 'fee_paid', 'status']


# Shape of the request body: FastAPI checks the input against this model
# and returns 422 automatically if a field is missing or has the wrong type
class EnrollmentCreate(BaseModel):
    student_name: str
    email: str
    course: str
    fee_paid: int


# Create a POST endpoint that returns 201 Created on success
@app.post("/enrollments", status_code=201)
def create_enrollment(new_enrollment: EnrollmentCreate):

    # Step 1: read all rows from the CSV file
    enrollments = read_csv_file(file_path)

    # Step 2: if the email already exists (ignoring case), return 409
    for enrollment in enrollments:
        if enrollment['email'].strip().lower() == new_enrollment.email.strip().lower():
            raise HTTPException(status_code=409, detail=f"Email {new_enrollment.email} is already enrolled")

    # Step 3: generate the next enrollment_id (highest existing id + 1)
    next_id = 101
    for enrollment in enrollments:
        if int(enrollment['enrollment_id']) >= next_id:
            next_id = int(enrollment['enrollment_id']) + 1

    # Step 4: build the complete record (new enrollments start as Active)
    record = {
        'enrollment_id': str(next_id),
        'student_name': new_enrollment.student_name.strip(),
        'email': new_enrollment.email.strip(),
        'course': new_enrollment.course.strip(),
        'fee_paid': str(new_enrollment.fee_paid),
        'status': 'Active',
    }

    # Step 5: save the record to the CSV file and return it
    append_csv_row(file_path, record)
    return record


# Function to read the CSV file and return the enrollments as a list of dictionaries
def read_csv_file(file_path):
    enrollments = []
    with open(file_path, mode='r') as file:
        csv_reader = csv.DictReader(file)
        for row in csv_reader:
            enrollments.append(row)
    return enrollments


# Function to add one row to the end of the CSV file
def append_csv_row(file_path, row):
    # If the file does not end with a newline, add one first,
    # otherwise the new row would be joined onto the last line
    with open(file_path, mode='rb') as file:
        content = file.read()
    needs_newline = len(content) > 0 and not content.endswith(b'\n')

    # newline='' stops Windows from writing blank lines between rows
    with open(file_path, mode='a', newline='') as file:
        if needs_newline:
            file.write('\n')
        csv_writer = csv.DictWriter(file, fieldnames=fieldnames)
        csv_writer.writerow(row)
