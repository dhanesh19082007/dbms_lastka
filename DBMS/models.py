import mysql.connector
from db import get_db_connection

class User:
    @staticmethod
    def authenticate(email, password):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        return user

class Student:
    @staticmethod
    def get_all():
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM students")
        students = cursor.fetchall()
        cursor.close()
        conn.close()
        return students

    @staticmethod
    def add(data):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO students (name, department, year, email)
            VALUES (%s, %s, %s, %s)
        """, (data['name'], data['department'], str(data['year']), data['email']))
        student_id = cursor.lastrowid
        conn.commit()
        cursor.close()
        conn.close()
        return {'message': 'Student added successfully', 'id': student_id}

    @staticmethod
    def update(student_id, data):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE students
            SET name=%s, department=%s, year=%s, email=%s
            WHERE id=%s
        """, (data['name'], data['department'], str(data['year']), data['email'], student_id))
        conn.commit()
        cursor.close()
        conn.close()
        return {'message': 'Student updated successfully'}

    @staticmethod
    def get_stats():
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT year, COUNT(*) FROM students GROUP BY year ORDER BY year")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        stats = {"labels": [str(r[0]) for r in rows], "values": [r[1] for r in rows]}
        return stats

    @staticmethod
    def export():
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, department, year, email FROM students")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return rows

class Faculty:
    @staticmethod
    def get_all():
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM faculty")
        faculty = cursor.fetchall()
        cursor.close()
        conn.close()
        return faculty

    @staticmethod
    def add(data):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO faculty (name, department, designation, email)
            VALUES (%s, %s, %s, %s)
        """, (data['name'], data['department'], data.get('designation', ''), data['email']))
        faculty_id = cursor.lastrowid
        conn.commit()
        cursor.close()
        conn.close()
        return {'message': 'Faculty added successfully', 'id': faculty_id}

    @staticmethod
    def update(faculty_id, data):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE faculty
            SET name=%s, department=%s, designation=%s, email=%s
            WHERE id=%s
        """, (data['name'], data['department'], data.get('designation', ''), data['email'], faculty_id))
        conn.commit()
        cursor.close()
        conn.close()
        return {'message': 'Faculty updated successfully'}

class Course:
    @staticmethod
    def get_all():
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
        return courses

    @staticmethod
    def add(data):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO courses (name, credits, faculty_id)
            VALUES (%s, %s, %s)
        """, (data['name'], data['credits'], data['faculty_id']))
        conn.commit()
        cursor.close()
        conn.close()
        return {'message': 'Course added successfully'}

class Enrollment:
    @staticmethod
    def get_all():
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
        return enrollments

class Attendance:
    @staticmethod
    def get_all():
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
        return attendance

class Examination:
    @staticmethod
    def get_all():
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
        return exams

class Result:
    @staticmethod
    def get_all():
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

        return list(unique_results.values())
