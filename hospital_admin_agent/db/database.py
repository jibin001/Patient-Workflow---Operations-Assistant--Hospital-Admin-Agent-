import sqlite3
import os

DB_PATH = "hospital.db"


# ------------------------------
# CONNECT
# ------------------------------
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # return dict-like rows
    return conn


# ------------------------------
# INIT DB (CREATE TABLES)
# ------------------------------
def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Create tables
    cur.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_no TEXT UNIQUE NOT NULL,
            status TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            condition TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS operation_theatres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ot_no TEXT UNIQUE NOT NULL,
            status TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_type TEXT NOT NULL,
            status TEXT NOT NULL,
            patient_id TEXT,
            details TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS workflows (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT UNIQUE NOT NULL,
            summary TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()
    print("Database initialized: tables are ready!")


# ------------------------------
# UPSERT PATIENT
# ------------------------------
def upsert_patient(patient_id: str, name: str, condition: str):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO patients (patient_id, name, condition)
        VALUES (?, ?, ?)
        ON CONFLICT(patient_id) DO UPDATE SET
            name = excluded.name,
            condition = excluded.condition
    """, (patient_id, name, condition))

    conn.commit()
    conn.close()


# ------------------------------
# SET ROOM STATUS
# ------------------------------
def set_room_status(room_no: str, status: str):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO rooms (room_no, status)
        VALUES (?, ?)
        ON CONFLICT(room_no) DO UPDATE SET
            status = excluded.status
    """, (room_no, status))

    conn.commit()
    conn.close()


# ------------------------------
# SCHEDULE OT
# ------------------------------
def schedule_ot(ot_no: str, status: str):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO operation_theatres (ot_no, status)
        VALUES (?, ?)
        ON CONFLICT(ot_no) DO UPDATE SET
            status = excluded.status
    """, (ot_no, status))

    conn.commit()
    conn.close()


# ------------------------------
# CREATE TASK
# ------------------------------
def create_task(task_type: str, status: str, patient_id: str, details: str):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO tasks (task_type, status, patient_id, details)
        VALUES (?, ?, ?, ?)
    """, (task_type, status, patient_id, details))

    conn.commit()
    conn.close()

def get_room(room_no: str):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT room_no, status FROM rooms WHERE room_no = ?", (room_no,))
    row = cur.fetchone()
    conn.close()

    if row:
        return {"room_no": row[0], "status": row[1]}
    return None
