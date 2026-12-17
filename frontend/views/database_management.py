
import streamlit as st

from frontend.services.api_client import (
    api_get,
    api_delete,
    APIError
)

from frontend.components.header import render_header


def render_database_management():

    render_header(
        title="Database Management",
        subtitle="Manage students, lectures and database records safely.",
        icon="🗄️"
    )

    st.warning(
        "Deletion is permanent. Records linked to attendance "
        "or enrollments are protected by the backend."
    )

    # ==========================================
    # TABS
    # ==========================================

    students_tab, lectures_tab = st.tabs([
        "👨‍🎓 Students Management",
        "📚 Lectures Management"
    ])

    # ==========================================
    # STUDENTS MANAGEMENT
    # ==========================================

    with students_tab:

        st.subheader("Students")

        try:
            response = api_get(
                "/students",
                params={"active_only": False}
            )

            students = response.get("students", [])

            st.metric(
                "Total Students",
                len(students)
            )

            if not students:

                st.info("No students found.")

            else:

                student_options = {
                    (
                        f"{student['student_code']} - "
                        f"{student['full_name']} "
                        f"(ID: {student['id']})"
                    ): student["id"]
                    for student in students
                }

                selected_student_label = st.selectbox(
                    "Select Student",
                    options=list(student_options.keys()),
                    key="delete_student_select"
                )

                selected_student_id = student_options[
                    selected_student_label
                ]

                selected_student = next(
                    student for student in students
                    if student["id"] == selected_student_id
                )

                with st.expander("Student Details"):

                    st.write(
                        f"**Student Code:** "
                        f"{selected_student['student_code']}"
                    )

                    st.write(
                        f"**Full Name:** "
                        f"{selected_student['full_name']}"
                    )

                    st.write(
                        f"**Email:** "
                        f"{selected_student.get('email') or 'N/A'}"
                    )

                    st.write(
                        f"**Department:** "
                        f"{selected_student.get('department') or 'N/A'}"
                    )

                    st.write(
                        f"**Level:** "
                        f"{selected_student.get('level') or 'N/A'}"
                    )

                    st.write(
                        f"**Active:** "
                        f"{selected_student['is_active']}"
                    )

                st.divider()

                confirm_student = st.checkbox(
                    "I understand that deleting this student "
                    "cannot be undone.",
                    key=f"confirm_delete_student_{selected_student_id}"
                )

                if st.button(
                    "🗑️ Delete Student",
                    disabled=not confirm_student,
                    key=f"delete_student_{selected_student_id}",
                    type="primary"
                ):

                    try:

                        result = api_delete(
                            f"/students/{selected_student_id}"
                        )

                        st.success(
                            result.get(
                                "message",
                                "Student deleted successfully."
                            )
                        )

                        st.rerun()

                    except APIError as error:

                        st.error(str(error))

        except APIError as error:

            st.error(
                f"Could not load students: {error}"
            )

    # ==========================================
    # LECTURES MANAGEMENT
    # ==========================================

    with lectures_tab:

        st.subheader("Lectures")

        try:

            response = api_get(
                "/lectures",
                params={"active_only": False}
            )

            lectures = response.get("lectures", [])

            st.metric(
                "Total Lectures",
                len(lectures)
            )

            if not lectures:

                st.info("No lectures found.")

            else:

                lecture_options = {
                    (
                        f"{lecture['lecture_name']} - "
                        f"{lecture['course_name']} "
                        f"(ID: {lecture['id']})"
                    ): lecture["id"]
                    for lecture in lectures
                }

                selected_lecture_label = st.selectbox(
                    "Select Lecture",
                    options=list(lecture_options.keys()),
                    key="delete_lecture_select"
                )

                selected_lecture_id = lecture_options[
                    selected_lecture_label
                ]

                selected_lecture = next(
                    lecture for lecture in lectures
                    if lecture["id"] == selected_lecture_id
                )

                with st.expander("Lecture Details"):

                    st.write(
                        f"**Lecture Name:** "
                        f"{selected_lecture['lecture_name']}"
                    )

                    st.write(
                        f"**Course:** "
                        f"{selected_lecture['course_name']}"
                    )

                    st.write(
                        f"**Date:** "
                        f"{selected_lecture['lecture_date']}"
                    )

                    st.write(
                        f"**Start Time:** "
                        f"{selected_lecture['start_time']}"
                    )

                    st.write(
                        f"**End Time:** "
                        f"{selected_lecture['end_time']}"
                    )

                    st.write(
                        f"**Active:** "
                        f"{selected_lecture['is_active']}"
                    )

                st.divider()

                confirm_lecture = st.checkbox(
                    "I understand that deleting this lecture "
                    "cannot be undone.",
                    key=f"confirm_delete_lecture_{selected_lecture_id}"
                )

                if st.button(
                    "🗑️ Delete Lecture",
                    disabled=not confirm_lecture,
                    key=f"delete_lecture_{selected_lecture_id}",
                    type="primary"
                ):

                    try:

                        result = api_delete(
                            f"/lectures/{selected_lecture_id}"
                        )

                        st.success(
                            result.get(
                                "message",
                                "Lecture deleted successfully."
                            )
                        )

                        st.rerun()

                    except APIError as error:

                        st.error(str(error))

        except APIError as error:

            st.error(
                f"Could not load lectures: {error}"
            )



''' 
import streamlit as st

from frontend.components.header import render_header
from frontend.services.api_client import api_get, api_delete, APIError


def render_students():
    response = api_get("/students", params={"active_only": False})
    students = response.get("students", [])

    st.metric("Total Students", len(students))

    if not students:
        st.info("No students found.")
        return

    lookup = {s["id"]: s for s in students}

    selected_id = st.selectbox(
        "Select Student",
        list(lookup),
        format_func=lambda x: (
            f'{lookup[x].get("student_code", "-")} | '
            f'{lookup[x].get("full_name", "-")}'
        ),
        key="db_student"
    )

    student = lookup[selected_id]

    with st.container(border=True):
        st.markdown(f"### {student.get('full_name', '-')}")
        st.write(f"**Student Code:** {student.get('student_code', '-')}")
        st.write(f"**Email:** {student.get('email') or '-'}")
        st.write(f"**Department:** {student.get('department', '-')}")
        st.write(f"**Level:** {student.get('level', '-')}")
        st.write(
            f"**Status:** {'Active' if student.get('is_active') else 'Inactive'}"
        )

    st.warning(
        "Deleting a student is permanent. Students linked to attendance "
        "or enrollments are protected by the system."
    )

    confirm = st.checkbox(
        "I confirm that I want to permanently delete this student.",
        key=f"confirm_student_{selected_id}"
    )

    if st.button(
        "Delete Student",
        disabled=not confirm,
        type="primary",
        key="delete_student"
    ):
        try:
            api_delete(f"/students/{selected_id}")
            st.success("Student deleted successfully.")
            st.rerun()
        except APIError as error:
            st.error(f"Student could not be deleted: {error}")


def render_lectures():
    response = api_get("/lectures", params={"active_only": False})
    lectures = response.get("lectures", [])

    st.metric("Total Lectures", len(lectures))

    if not lectures:
        st.info("No lectures found.")
        return

    lookup = {item["id"]: item for item in lectures}

    selected_id = st.selectbox(
        "Select Lecture",
        list(lookup),
        format_func=lambda x: (
            f'{lookup[x].get("lecture_name", "-")} | '
            f'{lookup[x].get("course_name", "-")} | '
            f'{lookup[x].get("lecture_date", "-")}'
        ),
        key="db_lecture"
    )

    lecture = lookup[selected_id]

    with st.container(border=True):
        st.markdown(f"### {lecture.get('lecture_name', '-')}")
        st.write(f"**Course:** {lecture.get('course_name', '-')}")
        st.write(f"**Date:** {lecture.get('lecture_date', '-')}")
        st.write(
            f"**Time:** {lecture.get('start_time', '-')} - "
            f"{lecture.get('end_time', '-')}"
        )
        st.write(
            f"**Status:** {'Active' if lecture.get('is_active') else 'Inactive'}"
        )

    st.warning("Deleting a lecture is permanent.")

    confirm = st.checkbox(
        "I confirm that I want to permanently delete this lecture.",
        key=f"confirm_lecture_{selected_id}"
    )

    if st.button(
        "Delete Lecture",
        disabled=not confirm,
        type="primary",
        key="delete_lecture"
    ):
        try:
            api_delete(f"/lectures/{selected_id}")
            st.success("Lecture deleted successfully.")
            st.rerun()
        except APIError as error:
            st.error(f"Lecture could not be deleted: {error}")


def render_database_management():
    if st.session_state.get("user_role") != "owner":
        st.error("Access restricted. Owner permission is required.")
        return

    render_header(
        title="Database Management",
        subtitle="Manage student and lecture records.",
        icon="database"
    )

    st.warning(
        "Permanent deletion cannot be undone. "
        "Records connected to attendance or enrollments may be protected."
    )

    students_tab, lectures_tab = st.tabs([
        "Students",
        "Lectures"
    ])

    with students_tab:
        try:
            render_students()
        except APIError as error:
            st.error(f"Could not load student records: {error}")

    with lectures_tab:
        try:
            render_lectures()
        except APIError as error:
            st.error(f"Could not load lecture records: {error}")
'''