import sqlite3

DB_PATH = "hospital.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Rooms
    cur.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_no TEXT UNIQUE NOT NULL,
            status TEXT NOT NULL
        )
    """)

    # Patients
    cur.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            condition TEXT NOT NULL
        )
    """)

    # OTs
    cur.execute("""
        CREATE TABLE IF NOT EXISTS operation_theatres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ot_no TEXT UNIQUE NOT NULL,
            status TEXT NOT NULL
        )
    """)

    # Tasks
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_type TEXT NOT NULL,
            status TEXT NOT NULL,
            patient_id TEXT,
            details TEXT
        )
    """)

    # Workflows
    cur.execute("""
        CREATE TABLE IF NOT EXISTS workflows (
            date TEXT UNIQUE NOT NULL,
            summary TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()
    print("Database initialized successfully!")


# ROOM FUNCTIONS --------------------
def get_room(room_no: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT room_no, status FROM rooms WHERE room_no = ?", (room_no,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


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
    return True


def list_rooms():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT room_no, status FROM rooms")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


# OT FUNCTIONS ---------------------
def get_ot(ot_no: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT ot_no, status FROM operation_theatres WHERE ot_no = ?", (ot_no,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def set_ot_status(ot_no: str, status: str):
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
    return True


# TASK FUNCTIONS --------------------
def list_pending_tasks():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, task_type, status, patient_id, details
        FROM tasks
        WHERE status = 'pending'
    """)
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_task_status(task_id, status):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))
    conn.commit()
    conn.close()
    return True


def create_task(task_type, status, patient_id, details):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO tasks (task_type, status, patient_id, details)
        VALUES (?, ?, ?, ?)
    """, (task_type, status, patient_id, details))
    conn.commit()
    conn.close()
    return True


# WORKFLOW --------------------
def save_workflow_summary(date, summary_text):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT OR REPLACE INTO workflows(date, summary)
        VALUES(?, ?)
    """, (date, summary_text))
    conn.commit()
    conn.close()
    return True


def get_workflow_summary(date):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT summary FROM workflows WHERE date = ?", (date,))
    row = cur.fetchone()
    conn.close()
    return row["summary"] if row else None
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
    return True
def schedule_ot(ot_no: str, patient_id: str, details: str):
    """
    Schedules an OT by:
    1. Creating a pending task (OT scheduling task)
    2. Marking the OT status as occupied
    """
    # Mark OT as occupied
    set_ot_status(ot_no, "occupied")

    # Create scheduling task
    create_task(
        task_type="OT Scheduled",
        status="pending",
        patient_id=patient_id,
        details=f"OT: {ot_no} | Details: {details}"
    )

    return True
