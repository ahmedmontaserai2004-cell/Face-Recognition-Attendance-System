
import streamlit as st
import pandas as pd
import altair as alt

from frontend.components.header import render_header
from frontend.services.api_client import api_get, check_api_connection, APIError


# =====================================================
# DASHBOARD
# =====================================================

def render_dashboard():

    render_header(
        "Dashboard",
        "Overview of students, lectures and attendance performance",
        "bar-chart"
    )

    try:
        data = api_get("/dashboard/summary") or {}
        stats = data.get("statistics") or {}
        lectures = data.get("recent_lectures") or []

        if not isinstance(stats, dict):
            stats = {}

        if not isinstance(lectures, list):
            lectures = []

        # Statistics
        students = stats.get("total_students", 0)
        active_students = stats.get("active_students", 0)
        total_lectures = stats.get("total_lectures", 0)
        active_lectures = stats.get("active_lectures", 0)
        enrollments = stats.get("total_enrollments", 0)

        present = stats.get("present", 0)
        absent = stats.get("absent", 0)
        pending = stats.get("pending", 0)

        attendance = max(
            0,
            min(float(stats.get("attendance_percentage", 0)), 100)
        )

        # =================================================
        # SYSTEM OVERVIEW
        # =================================================

        st.markdown("## System Overview")
        st.caption("Quick summary of your attendance system")

        cards = [
            ("Total Students", students, f"{active_students} active", "#22C5D9"),
            ("Total Lectures", total_lectures, f"{active_lectures} active", "#8B7CFF"),
            ("Enrollments", enrollments, "Total registrations", "#28CFA5"),
            ("Attendance Rate", f"{attendance:.1f}%", "Overall performance", "#F5BB58")
        ]

        columns = st.columns(4, gap="medium")

        for column, (title, value, caption, accent) in zip(columns, cards):
            with column:
                with st.container(border=True):
                    st.markdown(
                        f"""
                        <div style="
                            height:4px;
                            background:{accent};
                            border-radius:5px;
                            margin-bottom:12px;
                        "></div>
                        """,
                        unsafe_allow_html=True
                    )

                    st.caption(title)

                    st.markdown(
                        f"""
                        <div style="
                            color:{accent};
                            font-size:30px;
                            font-weight:750;
                            margin:5px 0;
                        ">{value}</div>
                        """,
                        unsafe_allow_html=True
                    )

                    st.caption(caption)

        # =================================================
        # ATTENDANCE ANALYTICS
        # =================================================

        st.divider()

        left, right = st.columns([1.5, 1], gap="large")

        with left:
            st.markdown("## Attendance Statistics")
            st.caption("Overview of attendance records")

            chart_data = pd.DataFrame({
                "Category": ["Present", "Absent", "Pending"],
                "Students": [present, absent, pending]
            })

            dark_chart = (
                alt.Chart(chart_data)
                .mark_bar(
                    cornerRadiusEnd=7,
                    size=55
                )
                .encode(
                    x=alt.X(
                        "Category:N",
                        sort=None,
                        axis=alt.Axis(
                            title=None,
                            labelColor="#F1F5F9",
                            labelFontSize=12,
                            domainColor="#385477",
                            tickColor="#385477"
                        )
                    ),
                    y=alt.Y(
                        "Students:Q",
                        axis=alt.Axis(
                            title=None,
                            labelColor="#B8C7D9",
                            labelFontSize=11,
                            gridColor="#29415F",
                            gridOpacity=0.65,
                            domain=False
                        )
                    ),
                    color=alt.Color(
                        "Category:N",
                        scale=alt.Scale(
                            domain=["Present", "Absent", "Pending"],
                            range=["#28CFA5", "#FF7185", "#F5BB58"]
                        ),
                        legend=None
                    ),
                    tooltip=[
                        alt.Tooltip("Category:N", title="Status"),
                        alt.Tooltip("Students:Q", title="Count")
                    ]
                )
                .properties(
                    height=280,
                    background="transparent"
                )
                .configure_view(
                    strokeOpacity=0
                )
                .configure_axis(
                    titleColor="#F1F5F9"
                )
            )

            with st.container(border=True):
                st.altair_chart(
                    dark_chart,
                    use_container_width=True,
                    theme=None
                )

        # =================================================
        # ATTENDANCE PERFORMANCE
        # =================================================

        with right:
            st.markdown("## Attendance Performance")

            with st.container(border=True):
                st.metric(
                    "Attendance Rate",
                    f"{attendance:.1f}%"
                )

                st.progress(attendance / 100)

                st.caption(
                    "Percentage of recorded attendance marked present."
                )

            st.markdown("## Backend Connection")

            try:
                if check_api_connection():
                    st.success("Backend Online")
                else:
                    st.error("Backend Offline")

            except Exception:
                st.warning("Backend Status Unavailable")

        # =================================================
        # RECENT LECTURES
        # =================================================

        st.divider()

        st.markdown("## Recent Lectures")
        st.caption("Latest lectures registered in the system")

        if lectures:

            rows = [
                {
                    "Lecture": item.get("lecture_name", "-"),
                    "Course": item.get("course_name", "-"),
                    "Date": item.get("lecture_date", "-"),
                    "Start": item.get("start_time", "-"),
                    "End": item.get("end_time", "-"),
                    "Status": (
                        "Active" if item.get("is_active")
                        else "Inactive"
                    )
                }
                for item in lectures
                if isinstance(item, dict)
            ]

            st.dataframe(
                pd.DataFrame(rows),
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No recent lectures available.")

        # =================================================
        # REFRESH
        # =================================================

        if st.button("↻ Refresh Dashboard"):
            st.rerun()

    except APIError as e:
        st.error(f"Could not load dashboard data: {e}")

    except Exception as e:
        st.error(f"Dashboard error: {e}")
