
import streamlit as st

from frontend.config.settings import APP_TITLE, APP_ICON
from frontend.components.styles import load_styles
from frontend.components.sidebar import render_sidebar

from frontend.views.dashboard import render_dashboard
from frontend.views.students import render_students
from frontend.views.face_registration import render_face_registration
from frontend.views.lectures import render_lectures
from frontend.views.enrollment import render_enrollment
from frontend.views.database_management import render_database_management
from frontend.views.live_attendance import render_live_attendance
from frontend.views.reports import render_reports
from frontend.views.svm_model_testing import render_svm_model_testing

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# LOAD STYLES
# ==========================================

load_styles()


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

selected_page = render_sidebar()


# ==========================================
# PAGE ROUTER
# ==========================================

if selected_page == "Dashboard":

    render_dashboard()


elif selected_page == "Students":

    render_students()


elif selected_page == "Face Registration":

    render_face_registration()


elif selected_page == "Lectures":

    render_lectures()


elif selected_page == "Enrollment":

    render_enrollment()


elif selected_page == "Database Management":

    render_database_management()

elif selected_page == "Live Attendance":

    render_live_attendance()
elif selected_page == "Reports":
    render_reports()

elif selected_page == "SVM Model Testing":
    render_svm_model_testing()    
else:

    page_info = {
        "Live Attendance": (
            "Live Attendance",
            "Recognize students using the camera and record attendance.",
            "📷"
        ),

        "Reports": (
            "Attendance Reports",
            "View attendance records and reports.",
            "📈"
        )
    }

    page_data = page_info.get(selected_page)

    if page_data:

        title, subtitle, icon = page_data

        from frontend.components.header import render_header

        render_header(
            title=title,
            subtitle=subtitle,
            icon=icon
        )

        st.info(
            f"The {selected_page} page is under development."
        )

    else:

        st.error("Page not found.")
        
# python -m streamlit run frontend/app.py