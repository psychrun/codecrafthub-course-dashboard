from flask import Flask, jsonify, request
from flask_cors import CORS
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)

# --- ADDED ROOT ROUTE ---
@app.route('/', methods=['GET'])
def home():
    return "Welcome to the CodeCraftHub API! Go to /api/courses to see the data."
# ------------------------

# The name of the JSON file to store course data
COURSE_FILE = 'courses.json'

# Initialize an empty list to store courses if the file doesn't exist
courses = []

# Load existing courses from the JSON file if it exists
def load_courses():
    global courses
    try:
        with open(COURSE_FILE, 'r') as file:
            courses = json.load(file)
    except FileNotFoundError:
        # If the file doesn't exist, create an empty list
        courses = []
    except json.JSONDecodeError:
        # If the file exists but contains invalid JSON, create an empty list
        courses = []

# Save the courses to the JSON file
def save_courses():
    try:
        with open(COURSE_FILE, 'w') as file:
            json.dump(courses, file, indent=4)
    except IOError:
        # Handle file write errors
        return jsonify({'error': 'Error writing to file'}), 500

# Auto-generate a unique ID for each course
def generate_course_id():
    if len(courses) == 0:
        return 1
    return courses[-1]['id'] + 1

# Validate the course data
def validate_course_data(data):
    required_fields = ['name', 'description', 'target_date', 'status']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing required field: {field}'}), 400

    # Check if the status is valid
    valid_statuses = ['Not Started', 'In Progress', 'Completed']
    if data['status'] not in valid_statuses:
        return jsonify({'error': 'Invalid status value'}), 400

    # Check if the target_date is in the correct format
    try:
        datetime.strptime(data['target_date'], '%Y-%m-%d')
    except ValueError:
        return jsonify({'error': 'Invalid target_date format. Expected format: YYYY-MM-DD'}), 400

    return None

# Create a new course
@app.route('/api/courses', methods=['POST'])
def create_course():
    load_courses()

    # Get the course data from the request
    course_data = request.json

    # Validate the course data
    validation_error = validate_course_data(course_data)
    if validation_error:
        return validation_error

    # Generate a unique ID for the course
    course_id = generate_course_id()
    course_data['id'] = course_id

    # Set the created_at timestamp
    course_data['created_at'] = datetime.now().isoformat()

    # Add the course to the list
    courses.append(course_data)

    # Save the updated courses to the JSON file
    save_courses()

    return jsonify(course_data), 201

# Get all courses
@app.route('/api/courses', methods=['GET'])
def get_courses():
    load_courses()
    return jsonify(courses)

# Get a specific course by ID
@app.route('/api/courses/<int:course_id>', methods=['GET'])
def get_course(course_id):
    load_courses()

    # Find the course with the given ID
    course = next((course for course in courses if course['id'] == course_id), None)

    if course:
        return jsonify(course)
    else:
        return jsonify({'error': 'Course not found'}), 404

# Update an existing course
@app.route('/api/courses/<int:course_id>', methods=['PUT'])
def update_course(course_id):
    load_courses()

    # Find the course with the given ID
    course = next((course for course in courses if course['id'] == course_id), None)

    if course:
        # Get the updated course data from the request
        updated_data = request.json

        # Validate the updated course data
        validation_error = validate_course_data(updated_data)
        if validation_error:
            return validation_error

        # Update the course data
        course.update(updated_data)

        # Save the updated courses to the JSON file
        save_courses()

        return jsonify(course)
    else:
        return jsonify({'error': 'Course not found'}), 404

# Delete a course by ID
@app.route('/api/courses/<int:course_id>', methods=['DELETE'])
def delete_course(course_id):
    load_courses()

    # Find the index of the course with the given ID
    course_index = next((index for index, course in enumerate(courses) if course['id'] == course_id), None)

    if course_index is not None:
        # Remove the course from the list
        deleted_course = courses.pop(course_index)

        # Save the updated courses to the JSON file
        save_courses()

        return jsonify({'message': 'Course deleted successfully', 'deleted_course': deleted_course})
    else:
        return jsonify({'error': 'Course not found'}), 404

# --- UPDATED RUN COMMAND FOR CODESPACES ---
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
# ------------------------------------------
