
import streamlit as st

from frontend.components.header import render_header
from frontend.services.api_client import (
    api_get,
    APIError
)


# ==========================================
# DEPARTMENTS
# ==========================================

DEPARTMENTS = {
    "AI": "Artificial Intelligence",
    "CS": "Computer Science",
    "SW": "Software Engineering",
    "IS": "Information Systems",
    "IT": "Information Technology"
}


# ==========================================
# LEVELS
# ==========================================

LEVELS = {
    "1": "Level 1",
    "2": "Level 2",
    "3": "Level 3",
    "4": "Level 4"
}


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_department_code(department):

    if not department:
        return None

    department = str(department).strip()

    for code, name in DEPARTMENTS.items():

        if (
            department.upper() == code
            or department.lower() == name.lower()
        ):
            return code

    return None


def get_level_code(level):

    if not level:
        return None

    level = str(level).strip()

    for code, name in LEVELS.items():

        if (
            level == code
            or level.lower() == name.lower()
        ):
            return code

    return None


# ==========================================
# NAVIGATION CALLBACK
# ==========================================

def navigate_to_face_registration(student_id):

    st.session_state["selected_face_student"] = student_id

    st.session_state["face_registration_mode"] = (
        "Add Faces to Existing Student"
    )

    st.session_state["navigate_to_face_registration"] = True


# ==========================================
# STUDENTS PAGE
# ==========================================

def render_students():

    render_header(
        title="Students Management",
        subtitle="View, search and manage registered students.",
        icon="👨‍🎓"
    )

    st.markdown("### Student Directory")

    # ==========================================
    # LOAD STUDENTS
    # ==========================================

    try:

        response = api_get(
            "/students",
            params={"active_only": False}
        )

        if not isinstance(response, dict):
            st.error("Unexpected response format from backend.")
            return

        if response.get("status") != "success":
            st.error("Backend could not load students.")
            return

        students = response.get("students", [])

        if not isinstance(students, list):
            st.error("Students data format is invalid.")
            return

    except APIError as error:

        st.error(f"Could not load students: {error}")
        return

    # ==========================================
    # SEARCH
    # ==========================================

    search_query = st.text_input(
        "Search students",
        placeholder="Search by name or student code..."
    )

    filtered_students = [
        student for student in students

        if search_query.lower() in str(
            student.get("full_name", "")
        ).lower()

        or search_query.lower() in str(
            student.get("student_code", "")
        ).lower()
    ]

    # ==========================================
    # STATISTICS
    # ==========================================

    total_students = len(students)

    active_students = sum(
        1 for student in students
        if student.get("is_active", False)
    )

    inactive_students = total_students - active_students

    students_without_faces = sum(
        1 for student in students
        if student.get("face_embeddings_count", 0) == 0
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Students", total_students)

    with col2:
        st.metric("Active Students", active_students)

    with col3:
        st.metric("Inactive Students", inactive_students)

    with col4:
        st.metric("Without Face Data", students_without_faces)

    st.markdown("---")

    # ==========================================
    # STUDENTS LIST
    # ==========================================

    st.markdown(
        f"### Students ({len(filtered_students)})"
    )

    if not filtered_students:

        st.info("No students found.")
        return

    for student in filtered_students:

        student_id = student.get("id")

        student_name = student.get(
            "full_name", "Unknown"
        )

        student_code = student.get(
            "student_code", "N/A"
        )

        is_active = student.get(
            "is_active", False
        )

        face_count = student.get(
            "face_embeddings_count", 0
        )

        status = "Active" if is_active else "Inactive"

        current_department = str(
            student.get("department") or ""
        ).strip()

        current_department_code = get_department_code(
            current_department
        )

        current_level = str(
            student.get("level") or ""
        ).strip()

        current_level_code = get_level_code(
            current_level
        )

        with st.expander(
            f"{student_name} — {student_code} | {status}"
        ):

            # ======================================
            # STUDENT DETAILS
            # ======================================

            st.markdown("#### Student Information")

            col1, col2 = st.columns(2)

            with col1:

                st.write(f"**Student ID:** {student_id}")

                st.write(
                    f"**Email:** {student.get('email') or 'N/A'}"
                )

                department_display = (
                    DEPARTMENTS.get(
                        current_department_code,
                        current_department
                    )
                    if current_department
                    else "N/A"
                )

                st.write(
                    f"**Department:** {department_display}"
                )

            with col2:

                level_display = (
                    LEVELS.get(
                        current_level_code,
                        current_level
                    )
                    if current_level
                    else "N/A"
                )

                st.write(
                    f"**Level:** {level_display}"
                )

                st.write(f"**Status:** {status}")

            st.markdown("---")

            # ======================================
            # FACE EMBEDDINGS INFORMATION
            # ======================================

            st.markdown("#### Face Recognition Data")

            if face_count > 0:

                st.success(
                    f"Registered Face Embeddings: {face_count}"
                )

            else:

                st.warning(
                    "No face embeddings registered for this student."
                )

            # ======================================
            # ADD FACES BUTTON
            # ======================================

            st.button(
                "📸 Add Faces",
                key=f"add_faces_{student_id}",
                use_container_width=True,
                on_click=navigate_to_face_registration,
                args=(student_id,)
            )
