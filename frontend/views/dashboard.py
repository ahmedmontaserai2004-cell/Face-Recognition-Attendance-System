
import streamlit as st
import pandas as pd

from frontend.components.header import render_header
from frontend.services.api_client import (
    api_get,
    check_api_connection,
    APIError
)


# ==========================================
# PAGE STYLES
# ==========================================

def load_dashboard_styles():

    st.markdown(
        """
        <style>
        .dashboard-section {
            font-size: 19px;
            font-weight: 700;
            margin: 20px 0 12px 0;
        }

        .dashboard-subtitle {
            color: #94A3B8;
            font-size: 13px;
        }

        div[data-testid="stMetric"] {
            background-color: rgba(128, 128, 128, 0.08);
            border: 1px solid rgba(128, 128, 128, 0.18);
            padding: 18px;
            border-radius: 12px;
        }

        div[data-testid="stProgressBar"] {
            margin-top: 10px;
        }
        </style>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# DATA LOADING
# ==========================================

def load_dashboard_data():

    response = api_get("/dashboard/summary")

    if not isinstance(response, dict):
        raise APIError("Invalid dashboard response from backend.")

    if response.get("status") != "success":
        raise APIError("Dashboard summary could not be loaded.")

    statistics = response.get("statistics", {})
    recent_lectures = response.get("recent_lectures", [])

    if not isinstance(statistics, dict):
        raise APIError("Invalid dashboard statistics.")

    if not isinstance(recent_lectures, list):
        recent_lectures = []

    return {
        "statistics": statistics,
        "recent_lectures": recent_lectures
    }


# ==========================================
# METRIC CARD
# ==========================================

def render_metric(label, value, help_text=None):

    st.metric(
        label=label,
        value=value,
        help=help_text
    )


# ==========================================
# SYSTEM OVERVIEW
# ==========================================

def render_system_overview(statistics):

    st.markdown(
        '<div class="dashboard-section">System Overview</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        render_metric(
            "Total Students",
            statistics.get("total_students", 0),
            "All registered students"
        )

    with col2:
        render_metric(
            "Active Students",
            statistics.get("active_students", 0),
            "Currently active students"
        )

    with col3:
        render_metric(
            "Total Lectures",
            statistics.get("total_lectures", 0),
            "All registered lectures"
        )

    with col4:
        render_metric(
            "Active Lectures",
            statistics.get("active_lectures", 0),
            "Currently active lectures"
        )

    st.markdown("")

    col1, col2 = st.columns(2)

    with col1:
        render_metric(
            "Total Enrollments",
            statistics.get("total_enrollments", 0),
            "Total student lecture enrollments"
        )

    with col2:
        render_metric(
            "Recorded Attendance",
            statistics.get("recorded_lectures", 0),
            "Present + Absent records"
        )


# ==========================================
# ATTENDANCE OVERVIEW
# ==========================================

def render_attendance_overview(statistics):

    st.markdown(
        '<div class="dashboard-section">Attendance Analytics</div>',
        unsafe_allow_html=True
    )

    present = statistics.get("present", 0)
    absent = statistics.get("absent", 0)
    pending = statistics.get("pending", 0)

    total = present + absent + pending

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label="Present",
            value=present,
            delta=None
        )

    with col2:
        st.metric(
            label="Absent",
            value=absent,
            delta=None
        )

    with col3:
        st.metric(
            label="Pending",
            value=pending,
            delta=None
        )

    if total == 0:

        st.info(
            "No attendance data available yet."
        )

        return

    st.markdown("#### Attendance Distribution")

    chart_data = pd.DataFrame({
        "Status": ["Present", "Absent", "Pending"],
        "Students": [present, absent, pending]
    })

    st.bar_chart(
        chart_data,
        x="Status",
        y="Students",
        use_container_width=True
    )

    attendance_rate = statistics.get(
        "attendance_percentage",
        0
    )

    try:
        attendance_rate = float(attendance_rate)
    except (TypeError, ValueError):
        attendance_rate = 0.0

    attendance_rate = max(
        0.0,
        min(100.0, attendance_rate)
    )

    st.markdown("#### Recorded Attendance Rate")

    st.progress(
        attendance_rate / 100,
        text=f"{attendance_rate:.2f}%"
    )

    st.caption(
        "Calculated from recorded Present and Absent records only. "
        "Pending records are excluded."
    )


# ==========================================
# RECENT LECTURES
# ==========================================

def render_recent_lectures(lectures):

    st.markdown(
        '<div class="dashboard-section">Recent Lectures</div>',
        unsafe_allow_html=True
    )

    if not lectures:

        st.info("No lectures available yet.")

        return

    rows = []

    for lecture in lectures:

        rows.append({
            "Lecture": lecture.get(
                "lecture_name", "N/A"
            ),
            "Course": lecture.get(
                "course_name", "N/A"
            ),
            "Date": str(
                lecture.get("lecture_date", "N/A")
            ),
            "Start Time": str(
                lecture.get("start_time", "N/A")
            ),
            "End Time": str(
                lecture.get("end_time", "N/A")
            ),
            "Status": (
                "Active"
                if lecture.get("is_active")
                else "Inactive"
            )
        })

    df = pd.DataFrame(rows)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Status": st.column_config.TextColumn(
                "Status"
            )
        }
    )


# ==========================================
# SYSTEM INFORMATION
# ==========================================

def render_system_information(connected):

    st.markdown(
        '<div class="dashboard-section">System Information</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("#### Backend API")

        if connected:
            st.success("Connected and operational")
        else:
            st.error("Backend is unavailable")

    with col2:

        st.markdown("#### Recognition Engine")

        st.info(
            "Pretrained face recognition engine"
        )


# ==========================================
# MAIN DASHBOARD
# ==========================================

def render_dashboard():

    load_dashboard_styles()

    render_header(
        title="Dashboard",
        subtitle=(
            "Smart Attendance System — "
            "System overview and attendance analytics"
        ),
        icon="📊"
    )

    # ======================================
    # REFRESH CONTROLS
    # ======================================

    refresh_col, info_col = st.columns([1, 3])

    with refresh_col:

        refresh = st.button(
            "🔄 Refresh Dashboard",
            type="primary",
            use_container_width=True
        )

    with info_col:

        st.caption(
            "Dashboard data is retrieved from the backend summary API."
        )

    if refresh:
        st.rerun()

    # ======================================
    # BACKEND CONNECTION
    # ======================================

    connected, connection_data = check_api_connection()

    if not connected:

        st.error(
            f"Backend connection failed: {connection_data}"
        )

        st.warning(
            "Please start the FastAPI backend and refresh the dashboard."
        )

        return

    # ======================================
    # LOAD DASHBOARD DATA
    # ======================================

    try:

        with st.spinner("Loading dashboard data..."):

            data = load_dashboard_data()

    except APIError as error:

        st.error(
            f"Unable to load dashboard data: {error}"
        )

        return

    except Exception as error:

        st.error(
            f"Unexpected dashboard error: {error}"
        )

        return

    statistics = data["statistics"]
    recent_lectures = data["recent_lectures"]

    # ======================================
    # SYSTEM OVERVIEW
    # ======================================

    render_system_overview(statistics)

    st.divider()

    # ======================================
    # ATTENDANCE ANALYTICS
    # ======================================

    render_attendance_overview(statistics)

    st.divider()

    # ======================================
    # RECENT LECTURES
    # ======================================

    render_recent_lectures(recent_lectures)

    st.divider()

    # ======================================
    # SYSTEM INFORMATION
    # ======================================

    render_system_information(connected)

    st.divider()

    st.caption(
        "Smart Attendance System | Dashboard"
    )
