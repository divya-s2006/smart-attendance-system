"""
sample_data/setup_sample.py
────────────────────────────────────────────────────────────────────────────────
Demo script: Seed the database with sample student records and dummy attendance.

IMPORTANT: This script uses SYNTHETIC face encodings (random numpy arrays).
           These will NOT match any real face. It exists only to populate the
           dashboard with realistic-looking data for demo/presentation purposes.

Usage:
    cd smart_attendance_system
    python sample_data/setup_sample.py
────────────────────────────────────────────────────────────────────────────────
"""

import sys
import os

# Make sure we can import from the parent directory
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pickle
import sqlite3
from datetime import date, timedelta

from database import initialize_database, DB_PATH


# ─────────────────────────────────────────────
# Sample Student Data
# ─────────────────────────────────────────────

SAMPLE_STUDENTS = [
    {"student_id": "CS2024001", "name": "Arjun Kumar"},
    {"student_id": "CS2024002", "name": "Priya Sharma"},
    {"student_id": "CS2024003", "name": "Ravi Patel"},
    {"student_id": "CS2024004", "name": "Sneha Reddy"},
    {"student_id": "CS2024005", "name": "Mohammed Ali"},
    {"student_id": "CS2024006", "name": "Ananya Singh"},
    {"student_id": "CS2024007", "name": "Vikram Nair"},
    {"student_id": "CS2024008", "name": "Divya Menon"},
]


def create_dummy_encoding() -> bytes:
    """
    Generate a random 128-dimensional face encoding vector.
    NOTE: This is purely for demo purposes — will NOT match real faces.
    """
    dummy = np.random.uniform(-1, 1, 128).astype(np.float64)
    return pickle.dumps(dummy)


def seed_students(conn: sqlite3.Connection):
    """Insert sample students into the database."""
    cursor = conn.cursor()
    added = 0
    skipped = 0

    for student in SAMPLE_STUDENTS:
        try:
            cursor.execute("""
                INSERT INTO students (student_id, name, encoding, registered_at)
                VALUES (?, ?, ?, datetime('now'))
            """, (student["student_id"], student["name"], create_dummy_encoding()))
            added += 1
        except sqlite3.IntegrityError:
            skipped += 1  # Already exists

    conn.commit()
    print(f"  Students: {added} added, {skipped} already existed.")


def seed_attendance(conn: sqlite3.Connection):
    """
    Simulate attendance records for the past 7 days.
    Each student attends ~80% of days (randomly).
    """
    cursor = conn.cursor()
    added = 0
    today = date.today()

    import random
    random.seed(42)  # Reproducible randomness

    # Generate attendance for last 7 days
    for days_ago in range(7, 0, -1):
        attendance_date = (today - timedelta(days=days_ago)).strftime("%Y-%m-%d")

        for student in SAMPLE_STUDENTS:
            # 80% chance of attending
            if random.random() < 0.80:
                # Random time between 09:00 and 10:30
                hour = 9
                minute = random.randint(0, 90)
                if minute >= 60:
                    hour = 10
                    minute -= 60
                attendance_time = f"{hour:02d}:{minute:02d}:{random.randint(0, 59):02d}"

                try:
                    cursor.execute("""
                        INSERT INTO attendance (student_id, name, date, time, status)
                        VALUES (?, ?, ?, ?, 'Present')
                    """, (student["student_id"], student["name"],
                          attendance_date, attendance_time))
                    added += 1
                except sqlite3.IntegrityError:
                    pass  # Skip duplicates

    conn.commit()
    print(f"  Attendance: {added} records added across past 7 days.")


def main():
    print("=" * 55)
    print("  Smart Attendance System — Sample Data Setup")
    print("=" * 55)

    # Initialize DB schema
    initialize_database()

    # Connect and seed
    conn = sqlite3.connect(DB_PATH)

    print("\n[1] Seeding student records...")
    seed_students(conn)

    print("[2] Seeding sample attendance history...")
    seed_attendance(conn)

    conn.close()

    print("\n✅ Sample data setup complete!")
    print(f"   Database file: {os.path.abspath(DB_PATH)}")
    print("\n   Now run:  streamlit run main.py")
    print("=" * 55)


if __name__ == "__main__":
    main()
