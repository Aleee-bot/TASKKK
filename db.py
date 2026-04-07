import psycopg2
from dotenv import load_dotenv
import os
from psycopg2 import extras

load_dotenv()

def db_connection():
    try:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),  
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),  
            password=os.getenv("DB_PASSWORD")
        )
        return conn
    except Exception as e:
        print(f"Database connection error: {e}")
        return None

conn = db_connection()

if conn is not None:
    print("Database connection successful")
else:
    print("Database connection failed")


def run_query(sql: str):
    conn = db_connection()
    try:
        cursor = conn.cursor(cursor_factory=extras.RealDictCursor)
        cursor.execute(sql)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    except Exception as e:
        raise Exception(f"Query failed: {e}")
    finally:
        conn.close()
