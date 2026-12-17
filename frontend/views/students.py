
# import streamlit as st

# from frontend.components.header import render_header
# from frontend.services.api_client import (
#     api_get,
#     APIError
# )


# # ==========================================
# # DEPARTMENTS
# # ==========================================

# DEPARTMENTS = {
#     "AI": "Artificial Intelligence",
#     "CS": "Computer Science",
#     "SW": "Software Engineering",
#     "IS": "Information Systems",
#     "IT": "Information Technology"
# }


# # ==========================================
# # LEVELS
# # ==========================================

# LEVELS = {
#     "1": "Level 1",
#     "2": "Level 2",
#     "3": "Level 3",
#     "4": "Level 4"
# }


# # ==========================================
# # HELPER FUNCTIONS
# # ==========================================

# def get_department_code(department):

#     if not department:
#         return None

#     department = str(department).strip()

#     for code, name in DEPARTMENTS.items():

#         if (
#             department.upper() == code
#             or department.lower() == name.lower()
#         ):
#             return code

#     return None


# def get_level_code(level):

#     if not level:
#         return None

#     level = str(level).strip()

#     for code, name in LEVELS.items():

#         if (
#             level == code
#             or level.lower() == name.lower()
#         ):
#             return code

#     return None


# # ==========================================
# # NAVIGATION CALLBACK
# # ==========================================

# def navigate_to_face_registration(student_id):

#     st.session_state["selected_face_student"] = student_id

#     st.session_state["face_registration_mode"] = (
#         "Add Faces to Existing Student"
#     )

#     st.session_state["navigate_to_face_registration"] = True


# # ==========================================
# # STUDENTS PAGE
# # ==========================================

# def render_students():

#     render_header(
#         title="Students Management",
#         subtitle="View, search and manage registered students.",
#         icon="👨‍🎓"
#     )

#     st.markdown("### Student Directory")

#     # ==========================================
#     # LOAD STUDENTS
#     # ==========================================

#     try:

#         response = api_get(
#             "/students",
#             params={"active_only": False}
#         )

#         if not isinstance(response, dict):
#             st.error("Unexpected response format from backend.")
#             return

#         if response.get("status") != "success":
#             st.error("Backend could not load students.")
#             return

#         students = response.get("students", [])

#         if not isinstance(students, list):
#             st.error("Students data format is invalid.")
#             return

#     except APIError as error:

#         st.error(f"Could not load students: {error}")
#         return

#     # ==========================================
#     # SEARCH
#     # ==========================================

#     search_query = st.text_input(
#         "Search students",
#         placeholder="Search by name or student code..."
#     )

#     filtered_students = [
#         student for student in students

#         if search_query.lower() in str(
#             student.get("full_name", "")
#         ).lower()

#         or search_query.lower() in str(
#             student.get("student_code", "")
#         ).lower()
#     ]

#     # ==========================================
#     # STATISTICS
#     # ==========================================

#     total_students = len(students)

#     active_students = sum(
#         1 for student in students
#         if student.get("is_active", False)
#     )

#     inactive_students = total_students - active_students

#     students_without_faces = sum(
#         1 for student in students
#         if student.get("face_embeddings_count", 0) == 0
#     )

#     col1, col2, col3, col4 = st.columns(4)

#     with col1:
#         st.metric("Total Students", total_students)

#     with col2:
#         st.metric("Active Students", active_students)

#     with col3:
#         st.metric("Inactive Students", inactive_students)

#     with col4:
#         st.metric("Without Face Data", students_without_faces)

#     st.markdown("---")

#     # ==========================================
#     # STUDENTS LIST
#     # ==========================================

#     st.markdown(
#         f"### Students ({len(filtered_students)})"
#     )

#     if not filtered_students:

#         st.info("No students found.")
#         return

#     for student in filtered_students:

#         student_id = student.get("id")

#         student_name = student.get(
#             "full_name", "Unknown"
#         )

#         student_code = student.get(
#             "student_code", "N/A"
#         )

#         is_active = student.get(
#             "is_active", False
#         )

#         face_count = student.get(
#             "face_embeddings_count", 0
#         )

#         status = "Active" if is_active else "Inactive"

#         current_department = str(
#             student.get("department") or ""
#         ).strip()

#         current_department_code = get_department_code(
#             current_department
#         )

#         current_level = str(
#             student.get("level") or ""
#         ).strip()

#         current_level_code = get_level_code(
#             current_level
#         )

#         with st.expander(
#             f"{student_name} — {student_code} | {status}"
#         ):

#             # ======================================
#             # STUDENT DETAILS
#             # ======================================

#             st.markdown("#### Student Information")

#             col1, col2 = st.columns(2)

#             with col1:

#                 st.write(f"**Student ID:** {student_id}")

#                 st.write(
#                     f"**Email:** {student.get('email') or 'N/A'}"
#                 )

#                 department_display = (
#                     DEPARTMENTS.get(
#                         current_department_code,
#                         current_department
#                     )
#                     if current_department
#                     else "N/A"
#                 )

#                 st.write(
#                     f"**Department:** {department_display}"
#                 )

#             with col2:

#                 level_display = (
#                     LEVELS.get(
#                         current_level_code,
#                         current_level
#                     )
#                     if current_level
#                     else "N/A"
#                 )

#                 st.write(
#                     f"**Level:** {level_display}"
#                 )

#                 st.write(f"**Status:** {status}")

#             st.markdown("---")

#             # ======================================
#             # FACE EMBEDDINGS INFORMATION
#             # ======================================

#             st.markdown("#### Face Recognition Data")

#             if face_count > 0:

#                 st.success(
#                     f"Registered Face Embeddings: {face_count}"
#                 )

#             else:

#                 st.warning(
#                     "No face embeddings registered for this student."
#                 )

#             # ======================================
#             # ADD FACES BUTTON
#             # ======================================

#             st.button(
#                 "📸 Add Faces",
#                 key=f"add_faces_{student_id}",
#                 use_container_width=True,
#                 on_click=navigate_to_face_registration,
#                 args=(student_id,)
#             )




import streamlit as st
import pandas as pd

from frontend.components.header import render_header
from frontend.services.api_client import api_get, api_put, APIError


DEPARTMENTS = {
    "AI": "Artificial Intelligence",
    "CS": "Computer Science",
    "SW": "Software Engineering",
    "IS": "Information Systems",
    "IT": "Information Technology"
}

LEVELS = {
    "1": "Level 1",
    "2": "Level 2",
    "3": "Level 3",
    "4": "Level 4"
}


def get_department_code(value):
    value = str(value or "").strip()
    for code, name in DEPARTMENTS.items():
        if value.upper() == code or value.lower() == name.lower():
            return code
    return None


def get_level_code(value):
    value = str(value or "").strip()
    for code, name in LEVELS.items():
        if value == code or value.lower() == name.lower():
            return code
    return None


def navigate_to_face_registration(student_id):
    st.session_state["selected_face_student"] = student_id
    st.session_state["face_registration_mode"] = "Add Faces to Existing Student"
    st.session_state["navigate_to_face_registration"] = True


def render_students():
    render_header(
        "Students",
        "Manage student profiles and face registration",
        "👨‍🎓"
    )

    try:
        response = api_get("/students", params={"active_only": False})
        students = response.get("students", [])

        if not isinstance(students, list):
            students = []

        search = st.text_input(
            "Search Students",
            placeholder="Search by student name or code..."
        ).strip().lower()

        filtered = [
            s for s in students
            if search in str(s.get("full_name", "")).lower()
            or search in str(s.get("student_code", "")).lower()
        ]

        total = len(students)
        active = sum(bool(s.get("is_active")) for s in students)
        inactive = total - active
        without_faces = sum(
            int(s.get("face_embeddings_count") or 0) == 0
            for s in students
        )

        st.markdown("### Students Overview")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Students", total)
        c2.metric("Active", active)
        c3.metric("Inactive", inactive)
        c4.metric("Without Face Data", without_faces)

        st.divider()
        st.markdown(f"### Student Directory ({len(filtered)})")

        if not filtered:
            st.info("No students found.")
            return

        for student in filtered:
            student_id = student.get("id")
            name = student.get("full_name", "Unknown")
            code = student.get("student_code", "-")
            is_active = bool(student.get("is_active"))
            face_count = int(student.get("face_embeddings_count") or 0)

            with st.container(border=True):
                col1, col2, col3 = st.columns([3, 1, 1])

                with col1:
                    st.markdown(f"**{name}**")
                    st.caption(f"Student Code: {code}")

                with col2:
                    if is_active:
                        st.success("Active")
                    else:
                        st.error("Inactive")

                with col3:
                    st.caption(f"Face Records: {face_count}")

                details, actions = st.columns([2, 1])

                with details:
                    with st.expander("Student Details"):
                        st.write(f"**Email:** {student.get('email') or '-'}")
                        st.write(f"**Department:** {student.get('department') or '-'}")
                        st.write(f"**Level:** {student.get('level') or '-'}")

                        if face_count == 0:
                            st.warning("No face data registered.")

                with actions:
                    st.button(
                        "📸 Add Faces",
                        key=f"add_faces_{student_id}",
                        use_container_width=True,
                        on_click=navigate_to_face_registration,
                        args=(student_id,)
                    )

                with st.expander("Edit Student"):
                    with st.form(key=f"edit_student_{student_id}"):
                        student_code = st.text_input(
                            "Student Code",
                            value=str(code)
                        )
                        full_name = st.text_input(
                            "Full Name",
                            value=str(name)
                        )
                        email = st.text_input(
                            "Email",
                            value=str(student.get("email") or "")
                        )

                        current_dept = get_department_code(
                            student.get("department")
                        )
                        dept_codes = list(DEPARTMENTS)
                        dept_index = (
                            dept_codes.index(current_dept)
                            if current_dept in dept_codes else 0
                        )
                        department = st.selectbox(
                            "Department",
                            dept_codes,
                            index=dept_index,
                            format_func=lambda x: DEPARTMENTS[x]
                        )

                        current_level = get_level_code(
                            student.get("level")
                        )
                        level_codes = list(LEVELS)
                        level_index = (
                            level_codes.index(current_level)
                            if current_level in level_codes else 0
                        )
                        level = st.selectbox(
                            "Level",
                            level_codes,
                            index=level_index,
                            format_func=lambda x: LEVELS[x]
                        )

                        active_value = st.checkbox(
                            "Active Student",
                            value=is_active
                        )

                        submitted = st.form_submit_button(
                            "Save Changes",
                            use_container_width=True
                        )

                        if submitted:
                            payload = {
                                "student_code": student_code.strip(),
                                "full_name": full_name.strip(),
                                "email": email.strip() or None,
                                "department": department,
                                "level": level,
                                "is_active": active_value
                            }

                            try:
                                api_put(
                                    f"/students/{student_id}",
                                    json=payload
                                )
                                st.success("Student updated successfully.")
                                st.rerun()
                            except APIError as e:
                                st.error(f"Update failed: {e}")

    except APIError as e:
        st.error(f"Could not load students: {e}")
