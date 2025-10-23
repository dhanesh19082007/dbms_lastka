from flask import Flask, jsonify, request, render_template, Response, redirect, url_for, session
from db import get_db_connection
import csv
import io

app = Flask(__name__)
app.secret_key = "supersecretkey"  # ⚠️ change this in production

# ---------------- Authentication ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        if not email or not password:
            return render_template('login.html', error="Please enter both email and password")

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user:
            session['user'] = user['email']
            return redirect(url_for('home'))
        else:
            return render_template('login.html', error="Invalid email or password")

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))


# Require login for all pages except login
@app.before_request
def require_login():
    allowed_routes = ['login', 'static']
    if 'user' not in session and request.endpoint not in allowed_routes:
        return redirect(url_for('login'))


# ---------------- Home Page ----------------
@app.route('/')
def home():
    return render_template('index.html')

# ---------------- Frontend Pages ----------------
@app.route('/students')
def students_page():
    return render_template('students.html')

@app.route('/faculty')
def faculty_page():
    return render_template('faculty.html')

@app.route('/courses')
def courses_page():
    return render_template('courses.html')

@app.route('/results')
def results_page():
    return render_template('results.html')


# ---------------- API Routes ----------------
# ---------------- Students ----------------
@app.route('/api/students', methods=['GET'])
def get_students():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(students)

@app.route('/api/students', methods=['POST'])
def add_student():
    data = request.get_json()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO students (name, department, year, email)
        VALUES (%s, %s, %s, %s)
    """, (data['name'], data['department'], data['year'], data['email']))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'message': 'Student added successfully'})

@app.route('/api/students/<int:student_id>', methods=['PUT'])
def update_student(student_id):
    data = request.get_json()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE students
        SET name=%s, department=%s, year=%s, email=%s
        WHERE id=%s
    """, (data['name'], data['department'], data['year'], data['email'], student_id))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'message': 'Student updated successfully'})

# 📊 Stats
@app.route('/api/students/stats', methods=['GET'])
def student_stats():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT year, COUNT(*) FROM students GROUP BY year ORDER BY year")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    stats = {"labels": [str(r[0]) for r in rows], "values": [r[1] for r in rows]}
    return jsonify(stats)

# 📥 Export
@app.route('/api/students/export', methods=['GET'])
def export_students():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, department, year, email FROM students")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Name", "Department", "Year", "Email"])
    writer.writerows(rows)

    response = Response(output.getvalue(), mimetype="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=students.csv"
    return response


# ---------------- Faculty ----------------
@app.route('/api/faculty', methods=['GET'])
def get_faculty():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM faculty")
    faculty = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(faculty)

@app.route('/api/faculty', methods=['POST'])
def add_faculty():
    data = request.get_json()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO faculty (name, department, email)
        VALUES (%s, %s, %s)
    """, (data['name'], data['department'], data['email']))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'message': 'Faculty added successfully'})

@app.route('/api/faculty/<int:faculty_id>', methods=['PUT'])
def update_faculty(faculty_id):
    data = request.get_json()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE faculty
        SET name=%s, department=%s, email=%s
        WHERE id=%s
    """, (data['name'], data['department'], data['email'], faculty_id))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'message': 'Faculty updated successfully'})


# ---------------- Courses ----------------
@app.route('/api/courses', methods=['GET'])
def get_courses():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT c.id, c.name, c.credits, f.name as faculty_name
        FROM courses c
        JOIN faculty f ON c.faculty_id = f.id
    """)
    courses = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(courses)

@app.route('/api/courses', methods=['POST'])
def add_course():
    data = request.get_json()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO courses (name, credits, faculty_id)
        VALUES (%s, %s, %s)
    """, (data['name'], data['credits'], data['faculty_id']))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'message': 'Course added successfully'})


# ---------------- Enrollment ----------------
@app.route('/api/enrollments', methods=['GET'])
def get_enrollments():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT e.id, s.name as student, c.name as course, e.semester, e.year
        FROM enrollment e
        JOIN students s ON e.student_id = s.id
        JOIN courses c ON e.course_id = c.id
    """)
    enrollments = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(enrollments)


# ---------------- Attendance ----------------
@app.route('/api/attendance', methods=['GET'])
def get_attendance():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT a.id, s.name as student, c.name as course, a.date, a.status
        FROM attendance a
        JOIN students s ON a.student_id = s.id
        JOIN courses c ON a.course_id = c.id
    """)
    attendance = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(attendance)


# ---------------- Examinations ----------------
@app.route('/api/examinations', methods=['GET'])
def get_examinations():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT e.id, c.name as course, e.exam_type, e.exam_date
        FROM examination e
        JOIN courses c ON e.course_id = c.id
    """)
    exams = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(exams)


# ---------------- Results ----------------
@app.route('/api/results', methods=['GET'])
def get_results():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT r.id, s.name as student, s.year, c.name as course, r.marks, r.grade, r.exam_id
        FROM result r
        JOIN students s ON r.student_id = s.id
        JOIN examination e ON r.exam_id = e.id
        JOIN courses c ON e.course_id = c.id
    """)
    results = cursor.fetchall()
    cursor.close()
    conn.close()

    # Deduplicate -> highest marks per student-course
    unique_results = {}
    for r in results:
        key = (r['student'], r['course'])
        if key not in unique_results or r['marks'] > unique_results[key]['marks']:
            unique_results[key] = r

    return jsonify(list(unique_results.values()))


# ---------------- Run App ----------------
if __name__ == '__main__':
    app.run(debug=True)
