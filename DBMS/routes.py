from flask import Flask, jsonify, request, render_template, Response, redirect, url_for, session, flash
from models import User, Student, Faculty, Course, Enrollment, Attendance, Examination, Result
from utils import logger, validate_email, validate_required_fields
import csv
import io
from flask_paginate import Pagination, get_page_parameter

app = Flask(__name__)
app.secret_key = "supersecretkey"  # ⚠️ change this in production

# ---------------- Authentication ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        if not email or not password:
            logger.warning("Login attempt with missing email or password")
            return render_template('login.html', error="Please enter both email and password")

        user = User.authenticate(email, password)
        if user:
            session['user'] = user['email']
            logger.info(f"User {email} logged in successfully")
            return redirect(url_for('home'))
        else:
            logger.warning(f"Failed login attempt for email: {email}")
            return render_template('login.html', error="Invalid email or password")

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    logger.info("User logged out")
    return redirect(url_for('login'))

# Require login for all pages except login and API
@app.before_request
def require_login():
    allowed_routes = ['login', 'static']
    if request.path.startswith('/api'):
        return  # Allow API routes
    if 'user' not in session and request.endpoint not in allowed_routes:
        return redirect(url_for('login'))

# ---------------- Home Page ----------------
@app.route('/')
def home():
    return render_template('index.html')

# ---------------- Frontend Pages ----------------
@app.route('/students')
def students_page():
    page = request.args.get(get_page_parameter(), type=int, default=1)
    per_page = 10
    search = request.args.get('search', '')
    department_filter = request.args.get('department', '')
    year_filter = request.args.get('year', '')

    all_students = Student.get_all()
    filtered_students = all_students

    if search:
        filtered_students = [s for s in filtered_students if search.lower() in s['name'].lower() or search.lower() in s['email'].lower()]
    if department_filter:
        filtered_students = [s for s in filtered_students if s['department'] == department_filter]
    if year_filter:
        filtered_students = [s for s in filtered_students if s['year'] == year_filter]

    start = (page - 1) * per_page
    end = start + per_page
    students = filtered_students[start:end]

    pagination = Pagination(page=page, total=len(filtered_students), per_page=per_page, css_framework='bootstrap4')
    return render_template('students.html', students=students, pagination=pagination, search=search, department_filter=department_filter, year_filter=year_filter)

@app.route('/faculty')
def faculty_page():
    page = request.args.get(get_page_parameter(), type=int, default=1)
    per_page = 10
    search = request.args.get('search', '')
    department_filter = request.args.get('department', '')

    all_faculty = Faculty.get_all()
    filtered_faculty = all_faculty

    if search:
        filtered_faculty = [f for f in filtered_faculty if search.lower() in f['name'].lower() or search.lower() in f['email'].lower()]
    if department_filter:
        filtered_faculty = [f for f in filtered_faculty if f['department'] == department_filter]

    start = (page - 1) * per_page
    end = start + per_page
    faculty = filtered_faculty[start:end]

    pagination = Pagination(page=page, total=len(filtered_faculty), per_page=per_page, css_framework='bootstrap4')
    return render_template('faculty.html', faculty=faculty, pagination=pagination, search=search, department_filter=department_filter)

@app.route('/courses')
def courses_page():
    page = request.args.get(get_page_parameter(), type=int, default=1)
    per_page = 10
    search = request.args.get('search', '')

    all_courses = Course.get_all()
    filtered_courses = all_courses

    if search:
        filtered_courses = [c for c in filtered_courses if search.lower() in c['name'].lower() or search.lower() in c['faculty_name'].lower()]

    start = (page - 1) * per_page
    end = start + per_page
    courses = filtered_courses[start:end]

    pagination = Pagination(page=page, total=len(filtered_courses), per_page=per_page, css_framework='bootstrap4')
    return render_template('courses.html', courses=courses, pagination=pagination, search=search)

@app.route('/results')
def results_page():
    page = request.args.get(get_page_parameter(), type=int, default=1)
    per_page = 10
    search = request.args.get('search', '')
    year_filter = request.args.get('year', '')

    all_results = Result.get_all()
    filtered_results = all_results

    if search:
        filtered_results = [r for r in filtered_results if search.lower() in r['student'].lower() or search.lower() in r['course'].lower()]
    if year_filter:
        filtered_results = [r for r in filtered_results if r['year'] == year_filter]

    start = (page - 1) * per_page
    end = start + per_page
    results = filtered_results[start:end]

    pagination = Pagination(page=page, total=len(filtered_results), per_page=per_page, css_framework='bootstrap4')
    return render_template('results.html', results=results, pagination=pagination, search=search, year_filter=year_filter)

# ---------------- API Routes ----------------
# ---------------- Students ----------------
@app.route('/api/students', methods=['GET'])
def get_students():
    try:
        students = Student.get_all()
        logger.info("Retrieved all students")
        return jsonify(students)
    except Exception as e:
        logger.error(f"Error retrieving students: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/students', methods=['POST'])
def add_student():
    try:
        data = request.get_json()
        is_valid, error_msg = validate_required_fields(data, ['name', 'department', 'year', 'email'])
        if not is_valid:
            return jsonify({'error': error_msg}), 400
        if not validate_email(data['email']):
            return jsonify({'error': 'Invalid email format'}), 400

        result = Student.add(data)
        logger.info(f"Added new student: {data['name']}")
        return jsonify(result), 201
    except Exception as e:
        logger.error(f"Error adding student: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/students/<int:student_id>', methods=['PUT'])
def update_student(student_id):
    try:
        data = request.get_json()
        is_valid, error_msg = validate_required_fields(data, ['name', 'department', 'year', 'email'])
        if not is_valid:
            return jsonify({'error': error_msg}), 400
        if not validate_email(data['email']):
            return jsonify({'error': 'Invalid email format'}), 400

        result = Student.update(student_id, data)
        logger.info(f"Updated student ID {student_id}")
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error updating student {student_id}: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/students/stats', methods=['GET'])
def student_stats():
    try:
        stats = Student.get_stats()
        return jsonify(stats)
    except Exception as e:
        logger.error(f"Error retrieving student stats: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/students/export', methods=['GET'])
def export_students():
    try:
        rows = Student.export()
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["ID", "Name", "Department", "Year", "Email"])
        writer.writerows(rows)

        response = Response(output.getvalue(), mimetype="text/csv")
        response.headers["Content-Disposition"] = "attachment; filename=students.csv"
        logger.info("Exported students to CSV")
        return response
    except Exception as e:
        logger.error(f"Error exporting students: {e}")
        return jsonify({'error': 'Internal server error'}), 500

# ---------------- Faculty ----------------
@app.route('/api/faculty', methods=['GET'])
def get_faculty():
    try:
        faculty = Faculty.get_all()
        return jsonify(faculty)
    except Exception as e:
        logger.error(f"Error retrieving faculty: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/faculty', methods=['POST'])
def add_faculty():
    try:
        data = request.get_json()
        is_valid, error_msg = validate_required_fields(data, ['name', 'department', 'email'])
        if not is_valid:
            return jsonify({'error': error_msg}), 400
        if not validate_email(data['email']):
            return jsonify({'error': 'Invalid email format'}), 400

        result = Faculty.add(data)
        logger.info(f"Added new faculty: {data['name']}")
        return jsonify(result), 201
    except Exception as e:
        logger.error(f"Error adding faculty: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/faculty/<int:faculty_id>', methods=['PUT'])
def update_faculty(faculty_id):
    try:
        data = request.get_json()
        is_valid, error_msg = validate_required_fields(data, ['name', 'department', 'email'])
        if not is_valid:
            return jsonify({'error': error_msg}), 400
        if not validate_email(data['email']):
            return jsonify({'error': 'Invalid email format'}), 400

        result = Faculty.update(faculty_id, data)
        logger.info(f"Updated faculty ID {faculty_id}")
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error updating faculty {faculty_id}: {e}")
        return jsonify({'error': 'Internal server error'}), 500

# ---------------- Courses ----------------
@app.route('/api/courses', methods=['GET'])
def get_courses():
    try:
        courses = Course.get_all()
        return jsonify(courses)
    except Exception as e:
        logger.error(f"Error retrieving courses: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/courses', methods=['POST'])
def add_course():
    try:
        data = request.get_json()
        is_valid, error_msg = validate_required_fields(data, ['name', 'credits', 'faculty_id'])
        if not is_valid:
            return jsonify({'error': error_msg}), 400

        result = Course.add(data)
        logger.info(f"Added new course: {data['name']}")
        return jsonify(result), 201
    except Exception as e:
        logger.error(f"Error adding course: {e}")
        return jsonify({'error': 'Internal server error'}), 500

# ---------------- Enrollment ----------------
@app.route('/api/enrollments', methods=['GET'])
def get_enrollments():
    try:
        enrollments = Enrollment.get_all()
        return jsonify(enrollments)
    except Exception as e:
        logger.error(f"Error retrieving enrollments: {e}")
        return jsonify({'error': 'Internal server error'}), 500

# ---------------- Attendance ----------------
@app.route('/api/attendance', methods=['GET'])
def get_attendance():
    try:
        attendance = Attendance.get_all()
        return jsonify(attendance)
    except Exception as e:
        logger.error(f"Error retrieving attendance: {e}")
        return jsonify({'error': 'Internal server error'}), 500

# ---------------- Examinations ----------------
@app.route('/api/examinations', methods=['GET'])
def get_examinations():
    try:
        exams = Examination.get_all()
        return jsonify(exams)
    except Exception as e:
        logger.error(f"Error retrieving examinations: {e}")
        return jsonify({'error': 'Internal server error'}), 500

# ---------------- Results ----------------
@app.route('/api/results', methods=['GET'])
def get_results():
    try:
        results = Result.get_all()
        return jsonify(results)
    except Exception as e:
        logger.error(f"Error retrieving results: {e}")
        return jsonify({'error': 'Internal server error'}), 500

# ---------------- Run App ----------------
if __name__ == '__main__':
    app.run(debug=True)
