#-----------------------------------------------------------------------------
""" Activity 1: Course Enrollment Management

DELETE /enrollments/{enrollment_id}
Delete an existing enrollment from enrollments.csv.
Return 204 No Content on success; 404 if the ID does not exist. """
#-----------------------------------------------------------------------------

from fastapi import FastAPI, HTTPException, Response
import csv

app = FastAPI()

file_path = 'data/enrollments.csv'

# Column order of the CSV file (same as the header row)
fieldnames = ['enrollment_id', 'student_name', 'email', 'course', 'fee_paid', 'status']


# Create a DELETE endpoint that returns 204 No Content on success
@app.delete("/enrollments/{enrollment_id}", status_code=204)
def delete_enrollment(enrollment_id: str):

    # Step 1: read all rows from the CSV file
    enrollments = read_csv_file(file_path)

    # Step 2: keep every enrollment except the one with this id
    remaining = []
    for enrollment in enrollments:
        if enrollment['enrollment_id'] != enrollment_id:
            remaining.append(enrollment)

    # Step 3: if nothing was removed, the id does not exist - return 404
    if len(remaining) == len(enrollments):
        raise HTTPException(status_code=404, detail=f"Enrollment {enrollment_id} not found")

    # Step 4: save the remaining rows back to the CSV file
    write_csv_file(file_path, remaining)

    # Step 5: 204 means success with an empty body
    return Response(status_code=204)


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
