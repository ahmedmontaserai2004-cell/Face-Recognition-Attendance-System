
import streamlit as st
from datetime import date, datetime

from frontend.components.header import render_header
from frontend.services.api_client import (
    api_get,
    api_post,
    api_delete,
    APIError
)


# =============================================
# HELPER FUNCTIONS
# =============================================

def load_students():

    try:
        response = api_get(
            "/students",
            params={"active_only": False}
        )

        if not isinstance(response, dict):
            st.error("Unexpected students response format.")
            return []

        if response.get("status") != "success":
            st.error("Could not load students.")
            return []

        return response.get("students", [])

    except APIError as error:
        st.error(f"Could not load students: {error}")
        return []


def load_lectures():

    try:
        response = api_get(
            "/lectures",
            params={"active_only": False}
        )

        if not isinstance(response, dict):
            st.error("Unexpected lectures response format.")
            return []

        if response.get("status") != "success":
            st.error("Could not load lectures.")
            return []

        return response.get("lectures", [])

    except APIError as error:
        st.error(f"Could not load lectures: {error}")
        return []


def format_date(value):

    if not value:
        return "N/A"

    try:
        return date.fromisoformat(
            str(value)[:10]
        ).strftime("%d %b %Y")

    except ValueError:
        return str(value)


# =============================================
# ENROLLMENT PAGE
# =============================================

def render_enrollment():

    render_header(
        title="Lecture Enrollment",
        subtitle="Enroll students in lectures and manage their registrations.",
        icon="📝"
    )

    tab1, tab2, tab3 = st.tabs([
        "Enroll Student",
        "Lecture Enrollments",
        "Student Enrollments"
    ])

    # Load data
    students = load_students()
    lectures = load_lectures()

    active_students = [
        student for student in students
        if student.get("is_active", False)
    ]

    active_lectures = [
        lecture for lecture in lectures
        if lecture.get("is_active", False)
    ]

    # =========================================
    # TAB 1: ENROLL STUDENT
    # =========================================

    with tab1:

        st.markdown("### Enroll Student in Lecture")

        st.write(
            "Select an active student and an active lecture."
        )

        if not active_students:
            st.warning("No active students available.")

        elif not active_lectures:
            st.warning("No active lectures available.")

        else:

            student_options = {
                (
                    f"{student.get('full_name')} "
                    f"— {student.get('student_code')}"
                ): student
                for student in active_students
            }

            lecture_options = {
                (
                    f"{lecture.get('lecture_name')} "
                    f"— {lecture.get('course_name')} "
                    f"(ID: {lecture.get('id')})"
                ): lecture
                for lecture in active_lectures
            }

            with st.form("enroll_student_form"):

                selected_student_label = st.selectbox(
                    "Select Student",
                    options=list(student_options.keys())
                )

                selected_lecture_label = st.selectbox(
                    "Select Lecture",
                    options=list(lecture_options.keys())
                )

                enroll_submitted = st.form_submit_button(
                    "Enroll Student",
                    use_container_width=True
                )

            if enroll_submitted:

                selected_student = student_options[
                    selected_student_label
                ]

                selected_lecture = lecture_options[
                    selected_lecture_label
                ]

                payload = {
                    "student_id": selected_student["id"],
                    "lecture_id": selected_lecture["id"]
                }

                try:

                    response = api_post(
                        "/enrollments",
                        json=payload
                    )

                    if response.get("status") == "enrolled":

                        st.success(
                            "Student enrolled successfully!"
                        )

                        st.markdown("### Enrollment Information")

                        col1, col2 = st.columns(2)

                        with col1:
                            st.write("**Student**")
                            st.write(
                                selected_student.get("full_name")
                            )

                            st.write("**Student Code**")
                            st.write(
                                selected_student.get("student_code")
                            )

                        with col2:
                            st.write("**Lecture**")
                            st.write(
                                selected_lecture.get("lecture_name")
                            )

                            st.write("**Course**")
                            st.write(
                                selected_lecture.get("course_name")
                            )

                    elif response.get("status") == "student_not_found":

                        st.error("Student does not exist.")

                    elif response.get("status") == "lecture_not_found":

                        st.error("Lecture does not exist.")

                    elif response.get("status") == "student_inactive":

                        st.error("Cannot enroll an inactive student.")

                    elif response.get("status") == "lecture_inactive":

                        st.error("Cannot enroll in an inactive lecture.")

                    else:

                        st.warning(
                            response.get(
                                "message",
                                "Unexpected enrollment response."
                            )
                        )

                except APIError as error:

                    st.error(
                        f"Could not enroll student: {error}"
                    )

    # =========================================
    # TAB 2: LECTURE ENROLLMENTS
    # =========================================

    with tab2:

        st.markdown("### Students in a Lecture")

        if not lectures:

            st.info("No lectures found.")

        else:

            lecture_options = {
                (
                    f"{lecture.get('lecture_name')} "
                    f"— {lecture.get('course_name')} "
                    f"(ID: {lecture.get('id')})"
                ): lecture
                for lecture in lectures
            }

            selected_lecture_label = st.selectbox(
                "Select Lecture",
                options=list(lecture_options.keys()),
                key="view_lecture_enrollments"
            )

            selected_lecture = lecture_options[
                selected_lecture_label
            ]

            lecture_id = selected_lecture["id"]

            if st.button(
                "Load Enrolled Students",
                key="load_lecture_students"
            ):

                st.session_state["enrollment_lecture_id"] = lecture_id

            if st.session_state.get(
                "enrollment_lecture_id"
            ) == lecture_id:

                try:

                    response = api_get(
                        f"/lectures/{lecture_id}/students"
                    )

                    if response.get("status") == "success":

                        enrolled_students = response.get(
                            "students", []
                        )

                        total_students = response.get(
                            "total_students", 0
                        )

                        st.metric(
                            "Total Enrolled Students",
                            total_students
                        )

                        st.markdown("---")

                        if not enrolled_students:

                            st.info(
                                "No students enrolled in this lecture."
                            )

                        else:

                            for student in enrolled_students:

                                student_id = student.get(
                                    "student_id"
                                )

                                student_name = student.get(
                                    "full_name", "Unknown"
                                )

                                student_code = student.get(
                                    "student_code", "N/A"
                                )

                                is_active = student.get(
                                    "is_active", False
                                )

                                with st.expander(
                                    f"{student_name} — {student_code}"
                                ):

                                    col1, col2 = st.columns(2)

                                    with col1:

                                        st.write(
                                            f"**Student ID:** {student_id}"
                                        )

                                        st.write(
                                            f"**Student Code:** {student_code}"
                                        )

                                    with col2:

                                        st.write(
                                            f"**Student Name:** {student_name}"
                                        )

                                        status = (
                                            "Active"
                                            if is_active
                                            else "Inactive"
                                        )

                                        st.write(
                                            f"**Status:** {status}"
                                        )

                                    confirm_remove = st.checkbox(
                                        "Confirm removing this student",
                                        key=f"confirm_remove_{lecture_id}_{student_id}"
                                    )

                                    if st.button(
                                        "Remove Student",
                                        key=f"remove_{lecture_id}_{student_id}",
                                        disabled=not confirm_remove
                                    ):

                                        try:

                                            delete_response = api_delete(
                                                f"/enrollments/{student_id}/{lecture_id}"
                                            )

                                            if delete_response.get(
                                                "status"
                                            ) == "removed":

                                                st.success(
                                                    "Student removed successfully."
                                                )

                                                st.session_state[
                                                    "enrollment_lecture_id"
                                                ] = None

                                            else:

                                                st.error(
                                                    delete_response.get(
                                                        "message",
                                                        "Enrollment could not be removed."
                                                    )
                                                )

                                        except APIError as error:

                                            st.error(
                                                f"Could not remove enrollment: {error}"
                                            )

                    elif response.get("status") == "lecture_not_found":

                        st.error("Lecture does not exist.")

                    else:

                        st.error(
                            "Could not load enrolled students."
                        )

                except APIError as error:

                    st.error(
                        f"Could not load lecture enrollments: {error}"
                    )

    # =========================================
    # TAB 3: STUDENT ENROLLMENTS
    # =========================================

    with tab3:

        st.markdown("### Lectures of a Student")

        if not students:

            st.info("No students found.")

        else:

            student_options = {
                (
                    f"{student.get('full_name')} "
                    f"— {student.get('student_code')}"
                ): student
                for student in students
            }

            selected_student_label = st.selectbox(
                "Select Student",
                options=list(student_options.keys()),
                key="view_student_enrollments"
            )

            selected_student = student_options[
                selected_student_label
            ]

            student_id = selected_student["id"]

            if st.button(
                "Load Student Lectures",
                key="load_student_lectures"
            ):

                st.session_state["enrollment_student_id"] = student_id

            if st.session_state.get(
                "enrollment_student_id"
            ) == student_id:

                try:

                    response = api_get(
                        f"/students/{student_id}/lectures"
                    )

                    if response.get("status") == "success":

                        enrolled_lectures = response.get(
                            "lectures", []
                        )

                        total_lectures = response.get(
                            "total_lectures", 0
                        )

                        st.metric(
                            "Total Enrolled Lectures",
                            total_lectures
                        )

                        st.markdown("---")

                        if not enrolled_lectures:

                            st.info(
                                "This student is not enrolled in any lecture."
                            )

                        else:

                            for lecture in enrolled_lectures:

                                lecture_id = lecture.get(
                                    "lecture_id"
                                )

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
                                    f"{lecture_name} — {course_name}"
                                ):

                                    st.write(
                                        f"**Lecture ID:** {lecture_id}"
                                    )

                                    st.write(
                                        f"**Lecture Name:** {lecture_name}"
                                    )

                                    st.write(
                                        f"**Course:** {course_name}"
                                    )

                                    st.write(
                                        f"**Date:** {format_date(lecture.get('lecture_date'))}"
                                    )

                                    status = (
                                        "Active"
                                        if is_active
                                        else "Inactive"
                                    )

                                    st.write(
                                        f"**Status:** {status}"
                                    )

                    elif response.get("status") == "student_not_found":

                        st.error("Student does not exist.")

                    else:

                        st.error(
                            "Could not load student enrollments."
                        )

                except APIError as error:

                    st.error(
                        f"Could not load student lectures: {error}"
                    )
