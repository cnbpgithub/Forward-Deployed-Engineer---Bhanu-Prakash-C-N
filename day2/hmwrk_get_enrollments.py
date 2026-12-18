#-----------------------------------------------------------------------------
""" Activity 1: Course Enrollment Management

GET /enrollments
Return all enrollments.
Optional query parameters:
  - course : filter by course name
  - status : filter by enrollment status
  - search : partial match on student_name, case-insensitive
Multiple filters work together (AND logic).
Example: GET /enrollments?course=FastAPI&status=Active """
#-----------------------------------------------------------------------------

from fastapi import FastAPI
import csv

app = FastAPI()

file_path = 'data/enrollments.csv'


# Create a GET endpoint with optional query parameters (all default to None)
@app.get("/enrollments")
def get_enrollments(course: str = None, status: str = None, search: str = None):

    # Step 1: read all rows from the CSV file
    enrollments = read_csv_file(file_path)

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

        # the row passed every filter that was given
        result.append(enrollment)

    # Step 3: return the matching enrollments (empty list if none match)
    return result


# Function to read the CSV file and return the enrollments as a list of dictionaries
def read_csv_file(file_path):
    enrollments = []
    with open(file_path, mode='r') as file:
        csv_reader = csv.DictReader(file)
        for row in csv_reader:
            enrollments.append(row)
    return enrollments
