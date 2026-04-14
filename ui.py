import streamlit as st
import cv2
import pandas as pd
import time
import numpy as np
import matplotlib.pyplot as plt
import os

from database import (
    add_student,
    get_all_students,
    student_exists,
    delete_student,
    mark_attendance,
    get_all_attendance,
    delete_attendance,
    clear_attendance
)

from face_recognition_module import process_frame, test_camera
from face_encoding import get_face_encoding


# 🔥 FACE MATCH FUNCTION
def find_match(known_encodings, face_encoding):
    if face_encoding is None or len(known_encodings) == 0:
        return None

    known_encodings = np.array(known_encodings)
    distances = np.linalg.norm(known_encodings - face_encoding, axis=1)
    min_index = np.argmin(distances)

    if distances[min_index] < 0.6:
        return min_index

    return None


# ─────────────────────────────
# Register Student
# ─────────────────────────────
def page_register_student():
    st.header("📋 Register Student")

    student_id = st.text_input("Student ID")
    student_name = st.text_input("Student Name")

    if st.button("Register Student", width="stretch"):

        if not student_id or not student_name:
            st.error("Please fill all fields")
            return

        if student_exists(student_id):
            st.error("Student ID already exists")
            return

        st.info("Opening camera...")

        working, cam_index = test_camera()
        if not working:
            st.error("Camera not detected ❌")
            return

        cap = cv2.VideoCapture(cam_index)
        frame_placeholder = st.empty()

        encoding = None
        start_time = time.time()

        while time.time() - start_time < 10:
            ret, frame = cap.read()
            if not ret:
                continue

            faces, frame = process_frame(frame)

            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_placeholder.image(frame_rgb, width="stretch")

            if len(faces) > 0:
                x, y, w, h = faces[0]
                face_crop = frame[y:y+h, x:x+w]
                encoding = get_face_encoding(face_crop)

                if encoding is not None:
                    st.success("Face captured ✅")
                    break

        cap.release()

        if encoding is not None:
            os.makedirs("images", exist_ok=True)
            image_path = f"images/{student_id}.jpg"
            cv2.imwrite(image_path, frame)

            success = add_student(student_id, student_name, encoding.tolist())

            if success:
                st.success(f"{student_name} registered successfully ✅")
        else:
            st.error("Face not detected ❌")

    st.divider()
    show_students()


# ─────────────────────────────
# Show Students
# ─────────────────────────────
def show_students():
    st.subheader("👥 Students List")

    students = get_all_students()

    if not students:
        st.info("No students yet")
        return

    for s in students:
        col1, col2 = st.columns([1, 3])

        with col1:
            image_path = f"images/{s['student_id']}.jpg"
            if os.path.exists(image_path):
                st.image(image_path, width=100)
            else:
                st.write("No Image")

        with col2:
            st.write(f"👤 Name: {s['name']}")
            st.write(f"🆔 ID: {s['student_id']}")
            st.divider()

    with st.expander("Delete Student"):
        ids = [s["student_id"] for s in students]

        if ids:
            selected = st.selectbox("Select ID", ids)

            if st.button("Delete Student", width="stretch"):
                delete_student(selected)
                st.success("Deleted ✅")
                st.rerun()


# ─────────────────────────────
# Live Attendance
# ─────────────────────────────
def page_live_attendance():
    st.header("🎥 Live Attendance")

    students = get_all_students()

    if not students:
        st.warning("Register students first")
        return

    encodings, names, ids = [], [], []

    for s in students:
        if s["encoding"] is not None:
            encodings.append(s["encoding"])
            names.append(s["name"])
            ids.append(s["student_id"])

    if st.button("Start Camera", width="stretch"):
        st.info("Opening camera...")

        working, cam_index = test_camera()
        if not working:
            st.error("Camera not detected ❌")
            return

        cap = cv2.VideoCapture(cam_index)
        frame_placeholder = st.empty()
        status_placeholder = st.empty()

        marked_ids = set()
        start_time = time.time()

        while time.time() - start_time < 15:
            ret, frame = cap.read()
            if not ret:
                continue

            faces, frame = process_frame(frame)

            for (x, y, w, h) in faces:

                face_crop = frame[y:y+h, x:x+w]
                face_encoding = get_face_encoding(face_crop)

                match_index = find_match(encodings, face_encoding)

                label = "Unknown"
                color = (0, 0, 255)

                if match_index is not None:
                    label = names[match_index]
                    student_id = ids[match_index]
                    color = (0, 255, 0)

                    status_placeholder.success(f"{label} Present ✅")

                    if student_id not in marked_ids:
                        mark_attendance(student_id, label)
                        marked_ids.add(student_id)
                else:
                    status_placeholder.error("Unknown Person ❌")

                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)

                cv2.putText(frame, label, (x, y-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_placeholder.image(frame_rgb, width="stretch")

        cap.release()
        st.success("Attendance session completed ✅")


# ─────────────────────────────
# Attendance History
# ─────────────────────────────
def page_attendance_history():
    st.header("📊 Attendance History")

    data = get_all_attendance()

    if data.empty:
        st.warning("No attendance records found")
        return

    selected_date = st.date_input("Select Date")

    if "timestamp" in data.columns:
        data["timestamp"] = pd.to_datetime(data["timestamp"])
        data["date"] = data["timestamp"].dt.date
        filtered_data = data[data["date"] == selected_date]
    else:
        filtered_data = data

    st.dataframe(filtered_data, use_container_width=True)

    st.subheader("📅 Monthly Report")

    df = data.copy()
    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df["day"] = df["timestamp"].dt.date

        daily_counts = df.groupby("day").size()
        st.line_chart(daily_counts)

    csv = filtered_data.to_csv(index=False).encode("utf-8")
    st.download_button("📥 CSV", csv, "attendance.csv", "text/csv")

    excel_file = "attendance.xlsx"
    filtered_data.to_excel(excel_file, index=False)

    with open(excel_file, "rb") as f:
        st.download_button("📊 Excel", f.read(), "attendance.xlsx")


# ─────────────────────────────
# Dashboard (FINAL CLEAN)
# ─────────────────────────────
def page_dashboard():
    st.markdown("## 📊 Smart Attendance Dashboard")

    students = get_all_students()
    data = get_all_attendance()

    total = len(students)
    present = data["student_id"].nunique() if not data.empty else 0
    absent = total - present
    percent = (present / total) * 100 if total > 0 else 0

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total", total)
    col2.metric("Present", present)
    col3.metric("Absent", absent)
    col4.metric("Attendance %", f"{percent:.1f}%")

    fig, ax = plt.subplots()
    ax.bar(["Present", "Absent"], [present, absent])
    st.pyplot(fig)


# ─────────────────────────────
# About
# ─────────────────────────────
def page_about():
    st.header("ℹ️ About")

    st.markdown("""
    ✅ Face Recognition Attendance System  
    ✅ Photo Capture 📸  
    ✅ Excel Export 📊  
    ✅ Monthly Graph 📅🔥  
    """)