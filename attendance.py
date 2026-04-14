"""
attendance.py - Attendance processing and CSV export logic
Bridges the face recognition module with database operations.
"""

import cv2
import numpy as np
import pandas as pd
from datetime import date, datetime
import io

from database import mark_attendance, get_attendance_by_date, get_all_attendance
from face_recognition_module import (
    load_known_encodings,
    recognize_faces_in_frame,
    draw_recognition_results
)


# ─────────────────────────────────────────────
# Live Attendance Session
# ─────────────────────────────────────────────

class AttendanceSession:
    """
    Manages a live attendance-taking session using the webcam.
    Tracks which students have been marked in the current session
    to provide real-time feedback.
    """

    def __init__(self):
        self.marked_today = set()       # student_ids marked in this session
        self.already_present = set()    # student_ids already in DB before session
        self.known_encodings = []
        self.known_names = []
        self.known_ids = []
        self._load_encodings()

    def _load_encodings(self):
        """Load all registered faces from the database."""
        self.known_encodings, self.known_names, self.known_ids = load_known_encodings()
        print(f"[Session] Loaded {len(self.known_encodings)} student encodings.")

    def refresh_encodings(self):
        """Reload encodings (call after registering a new student)."""
        self._load_encodings()

    def process_frame(self, frame: np.ndarray) -> tuple[np.ndarray, list[dict]]:
        """
        Process a single webcam frame: recognize faces and mark attendance.

        Args:
            frame (np.ndarray): BGR webcam frame

        Returns:
            tuple: (annotated_frame, list_of_recognition_events)
                   Each event dict has: name, student_id, status
                   status: "marked" | "duplicate" | "unknown"
        """
        events = []

        if not self.known_encodings:
            # No students registered yet — show warning overlay
            cv2.putText(frame, "No students registered!", (10, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)
            return frame, events

        # Detect and recognize faces
        recognized = recognize_faces_in_frame(
            frame, self.known_encodings, self.known_names, self.known_ids
        )

        # Process each recognized face
        for face in recognized:
            if face["student_id"] is None:
                events.append({"name": "Unknown", "student_id": None, "status": "unknown"})
                continue

            sid = face["student_id"]

            # Attempt to mark attendance
            result = mark_attendance(sid, face["name"])

            if result == "marked":
                self.marked_today.add(sid)
                events.append({
                    "name": face["name"],
                    "student_id": sid,
                    "status": "marked"
                })
                print(f"[✓] Attendance marked: {face['name']} ({sid})")

            elif result == "duplicate":
                if sid not in self.already_present:
                    self.already_present.add(sid)
                events.append({
                    "name": face["name"],
                    "student_id": sid,
                    "status": "duplicate"
                })

        # Draw annotations on frame
        annotated_frame = draw_recognition_results(frame, recognized)

        # Show session stats overlay
        stats_text = f"Marked today: {len(self.marked_today)} | Already present: {len(self.already_present)}"
        cv2.putText(annotated_frame, stats_text, (10, annotated_frame.shape[0] - 15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 0), 1)

        return annotated_frame, events

    def get_session_summary(self) -> dict:
        """Return a summary of the current session's activity."""
        return {
            "marked_count": len(self.marked_today),
            "duplicate_count": len(self.already_present),
            "marked_ids": list(self.marked_today)
        }


# ─────────────────────────────────────────────
# CSV Export
# ─────────────────────────────────────────────

def export_attendance_csv(target_date: str = None) -> bytes:
    """
    Export attendance records to a CSV file in memory.

    Args:
        target_date (str): Date in YYYY-MM-DD format, or None for all records

    Returns:
        bytes: CSV file content as bytes (for Streamlit download button)
    """
    if target_date:
        df = get_attendance_by_date(target_date)
        filename_hint = f"attendance_{target_date}.csv"
    else:
        df = get_all_attendance()
        filename_hint = "attendance_all.csv"

    if df.empty:
        # Return an empty CSV with headers
        df = pd.DataFrame(columns=["Student ID", "Name", "Date", "Time", "Status"])

    # Convert to CSV bytes
    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False)
    return csv_buffer.getvalue().encode("utf-8")


def get_attendance_stats() -> dict:
    """
    Compute high-level statistics for the dashboard.

    Returns:
        dict: Stats including total_students, today_present, total_records, etc.
    """
    from database import get_student_count, get_today_count

    today = date.today().strftime("%Y-%m-%d")
    all_df = get_all_attendance()

    stats = {
        "total_students": get_student_count(),
        "today_present": get_today_count(),
        "total_records": len(all_df),
        "today_date": datetime.now().strftime("%A, %B %d %Y"),
        "unique_days": all_df["Date"].nunique() if not all_df.empty else 0
    }
    return stats
