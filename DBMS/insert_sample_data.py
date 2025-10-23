import mysql.connector

def insert_sample_data():
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='root',
        database='college_db'
    )
    cursor = conn.cursor()

    # Insert sample students
    students_data = [
        ("John Doe", "Computer Science", "2023", "john.doe@example.com"),
        ("Jane Smith", "Electrical Engineering", "2022", "jane.smith@example.com"),
        ("Bob Johnson", "Mechanical Engineering", "2024", "bob.johnson@example.com"),
        ("Alice Brown", "Civil Engineering", "2023", "alice.brown@example.com"),
        ("Charlie Wilson", "Information Technology", "2022", "charlie.wilson@example.com"),
        ("Diana Prince", "Computer Science", "2024", "diana.prince@example.com"),
        ("Eve Adams", "Electrical Engineering", "2023", "eve.adams@example.com"),
        ("Frank Miller", "Mechanical Engineering", "2022", "frank.miller@example.com"),
        ("Grace Lee", "Civil Engineering", "2024", "grace.lee@example.com"),
        ("Henry Ford", "Information Technology", "2023", "henry.ford@example.com")
    ]

    cursor.executemany("""
        INSERT INTO students (name, department, year, email)
        VALUES (%s, %s, %s, %s)
    """, students_data)

    # Insert sample faculty
    faculty_data = [
        ("Dr. Sarah Davis", "Computer Science", "Professor", "sarah.davis@example.com"),
        ("Prof. Michael Chen", "Electrical Engineering", "Associate Professor", "michael.chen@example.com"),
        ("Dr. Emily Rodriguez", "Mechanical Engineering", "Assistant Professor", "emily.rodriguez@example.com"),
        ("Prof. David Kim", "Civil Engineering", "Professor", "david.kim@example.com"),
        ("Dr. Lisa Thompson", "Information Technology", "Associate Professor", "lisa.thompson@example.com"),
        ("Dr. Robert Johnson", "Computer Science", "Professor", "robert.johnson@example.com"),
        ("Prof. Maria Garcia", "Electrical Engineering", "Professor", "maria.garcia@example.com"),
        ("Dr. James Wilson", "Mechanical Engineering", "Associate Professor", "james.wilson@example.com")
    ]

    cursor.executemany("""
        INSERT INTO faculty (name, department, designation, email)
        VALUES (%s, %s, %s, %s)
    """, faculty_data)

    # Insert sample courses
    courses_data = [
        ("Data Structures", 3, 1),
        ("Algorithms", 4, 1),
        ("Circuit Analysis", 3, 2),
        ("Digital Systems", 3, 2),
        ("Thermodynamics", 3, 3),
        ("Fluid Mechanics", 4, 3),
        ("Structural Analysis", 3, 4),
        ("Concrete Technology", 3, 4),
        ("Web Development", 3, 5),
        ("Database Systems", 4, 5),
        ("Operating Systems", 3, 6),
        ("Computer Networks", 3, 6),
        ("Power Systems", 4, 7),
        ("Control Systems", 3, 7),
        ("Heat Transfer", 3, 8),
        ("Machine Design", 4, 8)
    ]

    cursor.executemany("""
        INSERT INTO courses (name, credits, faculty_id)
        VALUES (%s, %s, %s)
    """, courses_data)

    # Insert sample examinations
    exams_data = [
        (1, "Midterm", "2024-03-15"),
        (1, "Final", "2024-05-20"),
        (2, "Midterm", "2024-03-18"),
        (2, "Final", "2024-05-25"),
        (3, "Midterm", "2024-03-20"),
        (3, "Final", "2024-05-28"),
        (4, "Midterm", "2024-03-22"),
        (4, "Final", "2024-05-30"),
        (5, "Midterm", "2024-03-25"),
        (5, "Final", "2024-06-02")
    ]

    cursor.executemany("""
        INSERT INTO examination (course_id, exam_type, exam_date)
        VALUES (%s, %s, %s)
    """, exams_data)

    # Insert sample results
    results_data = [
        (1, 1, 85, "A"),
        (1, 2, 78, "B"),
        (2, 3, 92, "A"),
        (2, 4, 88, "A"),
        (3, 5, 76, "B"),
        (3, 6, 82, "A"),
        (4, 7, 65, "C"),
        (4, 8, 71, "B"),
        (5, 9, 89, "A"),
        (5, 10, 94, "A"),
        (6, 1, 73, "B"),
        (6, 2, 79, "B"),
        (7, 3, 68, "C"),
        (7, 4, 75, "B"),
        (8, 5, 81, "A"),
        (8, 6, 77, "B"),
        (9, 7, 55, "D"),
        (9, 8, 62, "C"),
        (10, 9, 87, "A"),
        (10, 10, 91, "A")
    ]

    cursor.executemany("""
        INSERT INTO result (student_id, exam_id, marks, grade)
        VALUES (%s, %s, %s, %s)
    """, results_data)

    conn.commit()
    cursor.close()
    conn.close()
    print("Sample data inserted successfully!")

if __name__ == "__main__":
    insert_sample_data()
