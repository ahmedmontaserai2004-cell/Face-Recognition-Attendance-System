
import streamlit as st
from datetime import date, time, datetime

from frontend.components.header import render_header
from frontend.services.api_client import (
    api_get,
    api_post,
    api_put,
    APIError
)


# =============================================
# HELPER FUNCTIONS
# =============================================

def load_lectures():

    try:
        response = api_get(
            "/lectures",
            params={"active_only": False}
        )

        if not isinstance(response, dict):
            st.error("Unexpected response format from backend.")
            return []

        if response.get("status") != "success":
            st.error("Could not load lectures.")
            return []

        return response.get("lectures", [])

    except APIError as error:
        st.error(f"Could not load lectures: {error}")
        return []


def format_time(value):

    if not value:
        return "N/A"

    try:
        return datetime.strptime(
            str(value)[:8],
            "%H:%M:%S"
        ).strftime("%I:%M %p")

    except ValueError:
        try:
            return datetime.strptime(
                str(value)[:5],
                "%H:%M"
            ).strftime("%I:%M %p")
        except ValueError:
            return str(value)


def format_date(value):

    if not value:
        return "N/A"

    try:
        return date.fromisoformat(
            str(value)[:10]
        ).strftime("%d %b %Y")

    except ValueError:
        return str(value)


def render_lecture_details(lecture):

    st.markdown("### Lecture Information")

    col1, col2 = st.columns(2)

    with col1:

        st.write("**Lecture ID**")
        st.write(lecture.get("id", "N/A"))

        st.write("**Lecture Name**")
        st.write(lecture.get("lecture_name", "N/A"))

        st.write("**Course Name**")
        st.write(lecture.get("course_name", "N/A"))

    with col2:

        st.write("**Lecture Date**")
        st.write(format_date(lecture.get("lecture_date")))

        st.write("**Start Time**")
        st.write(format_time(lecture.get("start_time")))

        st.write("**End Time**")
        st.write(format_time(lecture.get("end_time")))

    st.write("**Status**")

    if lecture.get("is_active"):
        st.success("Active")
    else:
        st.warning("Inactive")


# =============================================
# MAIN LECTURES PAGE
# =============================================

def render_lectures():

    render_header(
        title="Lectures Management",
        subtitle="Create, view and update academic lectures.",
        icon="📚"
    )

    tab1, tab2 = st.tabs([
        "All Lectures",
        "Create Lecture"
    ])

    # =========================================
    # ALL LECTURES
    # =========================================

    with tab1:

        st.markdown("### Lecture Directory")

        if st.button("Refresh Lectures"):
            st.rerun()

        lectures = load_lectures()

        total_lectures = len(lectures)

        active_lectures = sum(
            1 for lecture in lectures
            if lecture.get("is_active", False)
        )

        inactive_lectures = (
            total_lectures - active_lectures
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Lectures", total_lectures)
        col2.metric("Active Lectures", active_lectures)
        col3.metric("Inactive Lectures", inactive_lectures)

        st.markdown("---")

        if not lectures:

            st.info("No lectures found.")

        else:

            for lecture in lectures:

                lecture_id = lecture.get("id")

                lecture_name = lecture.get(
                    "lecture_name", "Unknown"
                )

                course_name = lecture.get(
                    "course_name", "Unknown"
                )

                is_active = lecture.get(
                    "is_active", False
                )

                with st.expander(
                    f"{lecture_name} — {course_name} (ID: {lecture_id})"
                ):

                    col1, col2 = st.columns(2)

                    with col1:

                        st.write(f"**Lecture ID:** {lecture_id}")

                        st.write(
                            f"**Lecture Name:** {lecture_name}"
                        )

                        st.write(
                            f"**Course:** {course_name}"
                        )

                    with col2:

                        st.write(
                            f"**Date:** {format_date(lecture.get('lecture_date'))}"
                        )

                        st.write(
                            f"**Start:** {format_time(lecture.get('start_time'))}"
                        )

                        st.write(
                            f"**End:** {format_time(lecture.get('end_time'))}"
                        )

                        status = (
                            "Active" if is_active else "Inactive"
                        )

                        st.write(f"**Status:** {status}")

            # =================================
            # UPDATE LECTURE
            # =================================

            st.markdown("---")

            st.markdown("### Update Lecture")

            lecture_options = {
                f"{item.get('lecture_name')} — ID {item.get('id')}":
                item
                for item in lectures
            }

            selected_label = st.selectbox(
                "Select lecture to update",
                options=list(lecture_options.keys())
            )

            selected_lecture = lecture_options[selected_label]

            lecture_id = selected_lecture["id"]

            with st.form("update_lecture_form"):

                new_name = st.text_input(
                    "Lecture Name",
                    value=selected_lecture.get(
                        "lecture_name", ""
                    )
                )

                new_course = st.text_input(
                    "Course Name",
                    value=selected_lecture.get(
                        "course_name", ""
                    )
                )

                current_date = date.fromisoformat(
                    str(selected_lecture["lecture_date"])[:10]
                )

                current_start = time.fromisoformat(
                    str(selected_lecture["start_time"])
                )

                current_end = time.fromisoformat(
                    str(selected_lecture["end_time"])
                )

                new_date = st.date_input(
                    "Lecture Date",
                    value=current_date
                )

                new_start = st.time_input(
                    "Start Time",
                    value=current_start
                )

                new_end = st.time_input(
                    "End Time",
                    value=current_end
                )

                update_submitted = st.form_submit_button(
                    "Update Lecture"
                )

            if update_submitted:

                if not new_name.strip() or not new_course.strip():

                    st.error(
                        "Lecture Name and Course Name are required."
                    )

                elif new_end <= new_start:

                    st.error(
                        "End time must be after start time."
                    )

                else:

                    payload = {
                        "lecture_name": new_name.strip(),
                        "course_name": new_course.strip(),
                        "lecture_date": new_date.isoformat(),
                        "start_time": new_start.isoformat(),
                        "end_time": new_end.isoformat()
                    }

                    try:

                        response = api_put(
                            f"/lectures/{lecture_id}",
                            json=payload
                        )

                        if response.get("status") == "updated":

                            st.success(
                                "Lecture updated successfully!"
                            )

                            st.rerun()

                        else:

                            st.error(
                                "Could not update lecture."
                            )

                    except APIError as error:

                        st.error(
                            f"Could not update lecture: {error}"
                        )

    # =========================================
    # CREATE LECTURE
    # =========================================

    with tab2:

        st.markdown("### Create New Lecture")

        with st.form("create_lecture_form"):

            lecture_name = st.text_input(
                "Lecture Name *",
                placeholder="Example: Lecture 2"
            )

            course_name = st.text_input(
                "Course Name *",
                placeholder="Example: Machine Learning"
            )

            lecture_date = st.date_input(
                "Lecture Date",
                value=date.today()
            )

            col1, col2 = st.columns(2)

            with col1:

                start_time = st.time_input(
                    "Start Time",
                    value=time(9, 0),
                    key="create_start_time"
                )

            with col2:

                end_time = st.time_input(
                    "End Time",
                    value=time(11, 0),
                    key="create_end_time"
                )

            create_submitted = st.form_submit_button(
                "Create Lecture"
            )

        if create_submitted:

            if not lecture_name.strip() or not course_name.strip():

                st.error(
                    "Lecture Name and Course Name are required."
                )

            elif end_time <= start_time:

                st.error(
                    "End time must be after start time."
                )

            else:

                payload = {
                    "lecture_name": lecture_name.strip(),
                    "course_name": course_name.strip(),
                    "lecture_date": lecture_date.isoformat(),
                    "start_time": start_time.isoformat(),
                    "end_time": end_time.isoformat()
                }

                try:

                    response = api_post(
                        "/lectures",
                        json=payload
                    )

                    if response.get("status") == "created":

                        lecture = response.get("lecture", {})

                        st.success(
                            "Lecture created successfully!"
                        )

                        st.divider()

                        render_lecture_details(lecture)

                    else:

                        st.error(
                            "Could not create lecture."
                        )

                except APIError as error:

                    st.error(
                        f"Could not create lecture: {error}"
                    )
