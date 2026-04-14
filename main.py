import streamlit as st
import database

from ui import (
    page_register_student,
    page_live_attendance,
    page_dashboard,
    page_about,
    page_attendance_history
)

# ── Streamlit Config ──
st.set_page_config(
    page_title="Smart Attendance System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": "Smart Attendance System using Face Recognition | Final Year Project"
    }
)

# ── Initialize Database (SAFE GUARD ADDED) ──
@st.cache_resource
def init_db():
    database.initialize_database()

init_db()


# ── Sidebar Navigation ──
def render_sidebar():
    with st.sidebar:

        st.markdown("""
        <div style='text-align: center; padding: 10px 0 20px 0;'>
            <h1 style='font-size: 2.5rem; margin: 0;'>🎓</h1>
            <h2 style='font-size: 1.2rem; margin: 4px 0 0 0; color: #4CAF50;'>
                Smart Attendance
            </h2>
            <p style='font-size: 0.75rem; color: #888; margin: 2px 0 0 0;'>
                Face Recognition System
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.divider()

        pages = {
            "🏠 Home / Dashboard": "dashboard",
            "📋 Register Student": "register",
            "🎥 Live Attendance": "live",
            "📊 Attendance History": "history",
            "ℹ️ About & Help": "about"
        }

        selected_label = st.radio(
            "Navigation",
            list(pages.keys()),
            label_visibility="collapsed"
        )

        st.divider()

        # Quick Stats
        st.markdown("**📊 Quick Stats**")
        col_a, col_b = st.columns(2)

        col_a.metric("Students", database.get_student_count())
        col_b.metric("Present Today", database.get_today_count())

        st.divider()
        st.caption("Built with ❤️ using Python, OpenCV & face_recognition")

        return pages[selected_label]


# ── Main App ──
def main():
    current_page = render_sidebar()

    try:
        if current_page == "dashboard":
            page_dashboard()

        elif current_page == "register":
            page_register_student()

        elif current_page == "live":
            page_live_attendance()

        elif current_page == "history":
            page_attendance_history()

        elif current_page == "about":
            page_about()

    except Exception as e:
        st.error(f"App error: {e}")


# ── Entry Point ──
if __name__ == "__main__":
    main()