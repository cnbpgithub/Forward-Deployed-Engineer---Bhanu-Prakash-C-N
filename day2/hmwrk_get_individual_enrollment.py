#-----------------------------------------------------------------------------
""" Activity 1: Course Enrollment Management

GET /enrollments/{enrollment_id}
Return a single enrollment by its enrollment_id.
Return 200 with the enrollment if found, else 404 with message in detail.
Example: GET /enrollments/101 """
#-----------------------------------------------------------------------------

from fastapi import FastAPI, HTTPException
import csv

app = FastAPI()

file_path = 'data/enrollments.csv'


# Create a GET endpoint that takes enrollment_id as a path parameter
@app.get("/enrollments/{enrollment_id}")
def get_enrollment(enrollment_id: str):

    # Step 1: read all rows from the CSV file
    enrollments = read_csv_file(file_path)

    # Step 2: go through each row and return the one whose id matches
    for enrollment in enrollments:
        if enrollment['enrollment_id'].strip() == enrollment_id.strip():
            return enrollment

    # Step 3: if no row matched, return 404
    raise HTTPException(status_code=404, detail=f"Enrollment {enrollment_id} not found")


# Function to read the CSV file and return the enrollments as a list of dictionaries
def read_csv_file(file_path):
    enrollments = []
    with open(file_path, mode='r') as file:
        csv_reader = csv.DictReader(file)
        for row in csv_reader:
            enrollments.append(row)
    return enrollments
