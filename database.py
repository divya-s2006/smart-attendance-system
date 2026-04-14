"""
database.py - FINAL PRO VERSION 🔥
"""

import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, date

DB_PATH = "attendance_system.db"


# ─────────────────────────────────────────────
# DB CONNECTION
# ─────────────────────────────────────────────
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ─────────────────────────────────────────────
# INITIALIZE DATABASE
# ─────────────────────────────────────────────
def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    # ✅ STUDENTS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            encoding BLOB,
            registered_at TEXT NOT NULL
        )
    """)

    # ✅ ATTENDANCE TABLE (UPDATED 🔥)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            name TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            timestamp TEXT,
            status TEXT DEFAULT 'Present'
        )
    """)

    conn.commit()
    conn.close()
    print("[DB] Database initialized successfully.")


# ─────────────────────────────────────────────
# STUDENT OPERATIONS
# ─────────────────────────────────────────────
def add_student(student_id: str, name: str, encoding_blob) -> bool:
    conn = get_connection()
    cursor = conn.cursor()

    try:
        if encoding_blob is not None:
            encoding_blob = np.array(encoding_blob, dtype=np.float64)
            encoding_blob = encoding_blob.tobytes()

        cursor.execute("""
            INSERT INTO students (student_id, name, encoding, registered_at)
            VALUES (?, ?, ?, ?)
        """, (
            student_id,
            name,
            encoding_blob,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        conn.commit()
        return True

    except Exception as e:
        print("DB ERROR:", e)
        return False

    finally:
        conn.close()


def get_all_students():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students")
    rows = cursor.fetchall()
    conn.close()

    students = []
    for row in rows:
        student = dict(row)

        if student["encoding"] is not None:
            arr = np.frombuffer(student["encoding"], dtype=np.float64)
            if arr.size == 128:
                student["encoding"] = arr
            else:
                student["encoding"] = None

        students.append(student)

    return students


def student_exists(student_id: str) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM students WHERE student_id = ?", (student_id,))
    exists = cursor.fetchone() is not None
    conn.close()
    return exists


def delete_student(student_id: str) -> bool:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
    conn.commit()

    deleted = cursor.rowcount > 0
    conn.close()
    return deleted


# ─────────────────────────────────────────────
# ATTENDANCE OPERATIONS
# ─────────────────────────────────────────────
def mark_attendance(student_id: str, name: str):
    if not student_id or not name:
        return "invalid"

    today = date.today().strftime("%Y-%m-%d")
    now = datetime.now().strftime("%H:%M:%S")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")  # 🔥 NEW

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 1 FROM attendance
        WHERE student_id=? AND date=?
    """, (student_id, today))

    if cursor.fetchone():
        conn.close()
        return "duplicate"

    cursor.execute("""
        INSERT INTO attendance (student_id, name, date, time, timestamp)
        VALUES (?, ?, ?, ?, ?)
    """, (student_id, name, today, now, timestamp))

    conn.commit()
    conn.close()
    return "marked"


# 🔥 Get all attendance
def get_all_attendance():
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT * FROM attendance ORDER BY date DESC, time DESC",
        conn
    )
    conn.close()
    return df


# 🔥 Get today's attendance
def get_today_attendance():
    today = date.today().strftime("%Y-%m-%d")

    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT * FROM attendance WHERE date=? ORDER BY time DESC",
        conn,
        params=(today,)
    )
    conn.close()
    return df


# ─────────────────────────────────────────────
# DELETE FEATURES
# ─────────────────────────────────────────────
def delete_attendance(record_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM attendance WHERE id=?", (record_id,))
    conn.commit()
    conn.close()


def clear_attendance():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM attendance")
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────
# DASHBOARD STATS
# ─────────────────────────────────────────────
def get_student_count() -> int:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")
    count = cursor.fetchone()[0]

    conn.close()
    return count


def get_today_count() -> int:
    today = date.today().strftime("%Y-%m-%d")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM attendance WHERE date = ?", (today,))
    count = cursor.fetchone()[0]

    conn.close()
    return count