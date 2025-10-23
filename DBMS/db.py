import mysql.connector

def get_db_connection():
    conn = mysql.connector.connect(
        host='localhost',
        user='root',       # replace with your MySQL username
        password='rootroot',       # replace with your MySQL password
        database='college_db'
    )
    return conn
