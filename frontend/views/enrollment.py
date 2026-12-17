
# import streamlit as st
# from datetime import date, datetime

# from frontend.components.header import render_header
# from frontend.services.api_client import (
#     api_get,
#     api_post,
#     api_delete,
#     APIError
# )


# # =============================================
# # HELPER FUNCTIONS
# # =============================================

# def load_students():

#     try:
#         response = api_get(
#             "/students",
#             params={"active_only": False}
#         )

#         if not isinstance(response, dict):
#             st.error("Unexpected students response format.")
#             return []

#         if response.get("status") != "success":
#             st.error("Could not load students.")
#             return []

#         return response.get("students", [])

#     except APIError as error:
#         st.error(f"Could not load students: {error}")
#         return []


# def load_lectures():

#     try:
#         response = api_get(
#             "/lectures",
#             params={"active_only": False}
#         )

#         if not isinstance(response, dict):
#             st.error("Unexpected lectures response format.")
#             return []

#         if response.get("status") != "success":
#             st.error("Could not load lectures.")
#             return []

#         return response.get("lectures", [])

#     except APIError as error:
#         st.error(f"Could not load lectures: {error}")
#         return []


# def format_date(value):

#     if not value:
#         return "N/A"

#     try:
#         return date.fromisoformat(
#             str(value)[:10]
#         ).strftime("%d %b %Y")

#     except ValueError:
#         return str(value)


# # =============================================
# # ENROLLMENT PAGE
# # =============================================

# def render_enrollment():

#     render_header(
#         title="Lecture Enrollment",
#         subtitle="Enroll students in lectures and manage their registrations.",
#         icon="📝"
#     )

#     tab1, tab2, tab3 = st.tabs([
#         "Enroll Student",
#         "Lecture Enrollments",
#         "Student Enrollments"
#     ])

#     # Load data
#     students = load_students()
#     lectures = load_lectures()

#     active_students = [
#         student for student in students
#         if student.get("is_active", False)
#     ]

#     active_lectures = [
#         lecture for lecture in lectures
#         if lecture.get("is_active", False)
#     ]

#     # =========================================
#     # TAB 1: ENROLL STUDENT
#     # =========================================

#     with tab1:

#         st.markdown("### Enroll Student in Lecture")

#         st.write(
#             "Select an active student and an active lecture."
#         )

#         if not active_students:
#             st.warning("No active students available.")

#         elif not active_lectures:
#             st.warning("No active lectures available.")

#         else:

#             student_options = {
#                 (
#                     f"{student.get('full_name')} "
#                     f"— {student.get('student_code')}"
#                 ): student
#                 for student in active_students
#             }

#             lecture_options = {
#                 (
#                     f"{lecture.get('lecture_name')} "
#                     f"— {lecture.get('course_name')} "
#                     f"(ID: {lecture.get('id')})"
#                 ): lecture
#                 for lecture in active_lectures
#             }

#             with st.form("enroll_student_form"):

#                 selected_student_label = st.selectbox(
#                     "Select Student",
#                     options=list(student_options.keys())
#                 )

#                 selected_lecture_label = st.selectbox(
#                     "Select Lecture",
#                     options=list(lecture_options.keys())
#                 )

#                 enroll_submitted = st.form_submit_button(
#                     "Enroll Student",
#                     use_container_width=True
#                 )

#             if enroll_submitted:

#                 selected_student = student_options[
#                     selected_student_label
#                 ]

#                 selected_lecture = lecture_options[
#                     selected_lecture_label
#                 ]

#                 payload = {
#                     "student_id": selected_student["id"],
#                     "lecture_id": selected_lecture["id"]
#                 }

#                 try:

#                     response = api_post(
#                         "/enrollments",
#                         json=payload
#                     )

#                     if response.get("status") == "enrolled":

#                         st.success(
#                             "Student enrolled successfully!"
#                         )

#                         st.markdown("### Enrollment Information")

#                         col1, col2 = st.columns(2)

#                         with col1:
#                             st.write("**Student**")
#                             st.write(
#                                 selected_student.get("full_name")
#                             )

#                             st.write("**Student Code**")
#                             st.write(
#                                 selected_student.get("student_code")
#                             )

#                         with col2:
#                             st.write("**Lecture**")
#                             st.write(
#                                 selected_lecture.get("lecture_name")
#                             )

#                             st.write("**Course**")
#                             st.write(
#                                 selected_lecture.get("course_name")
#                             )

#                     elif response.get("status") == "student_not_found":

#                         st.error("Student does not exist.")

#                     elif response.get("status") == "lecture_not_found":

#                         st.error("Lecture does not exist.")

#                     elif response.get("status") == "student_inactive":

#                         st.error("Cannot enroll an inactive student.")

#                     elif response.get("status") == "lecture_inactive":

#                         st.error("Cannot enroll in an inactive lecture.")

#                     else:

#                         st.warning(
#                             response.get(
#                                 "message",
#                                 "Unexpected enrollment response."
#                             )
#                         )

#                 except APIError as error:

#                     st.error(
#                         f"Could not enroll student: {error}"
#                     )

#     # =========================================
#     # TAB 2: LECTURE ENROLLMENTS
#     # =========================================

#     with tab2:

#         st.markdown("### Students in a Lecture")

#         if not lectures:

#             st.info("No lectures found.")

#         else:

#             lecture_options = {
#                 (
#                     f"{lecture.get('lecture_name')} "
#                     f"— {lecture.get('course_name')} "
#                     f"(ID: {lecture.get('id')})"
#                 ): lecture
#                 for lecture in lectures
#             }

#             selected_lecture_label = st.selectbox(
#                 "Select Lecture",
#                 options=list(lecture_options.keys()),
#                 key="view_lecture_enrollments"
#             )

#             selected_lecture = lecture_options[
#                 selected_lecture_label
#             ]

#             lecture_id = selected_lecture["id"]

#             if st.button(
#                 "Load Enrolled Students",
#                 key="load_lecture_students"
#             ):

#                 st.session_state["enrollment_lecture_id"] = lecture_id

#             if st.session_state.get(
#                 "enrollment_lecture_id"
#             ) == lecture_id:

#                 try:

#                     response = api_get(
#                         f"/lectures/{lecture_id}/students"
#                     )

#                     if response.get("status") == "success":

#                         enrolled_students = response.get(
#                             "students", []
#                         )

#                         total_students = response.get(
#                             "total_students", 0
#                         )

#                         st.metric(
#                             "Total Enrolled Students",
#                             total_students
#                         )

#                         st.markdown("---")

#                         if not enrolled_students:

#                             st.info(
#                                 "No students enrolled in this lecture."
#                             )

#                         else:

#                             for student in enrolled_students:

#                                 student_id = student.get(
#                                     "student_id"
#                                 )

#                                 student_name = student.get(
#                                     "full_name", "Unknown"
#                                 )

#                                 student_code = student.get(
#                                     "student_code", "N/A"
#                                 )

#                                 is_active = student.get(
#                                     "is_active", False
#                                 )

#                                 with st.expander(
#                                     f"{student_name} — {student_code}"
#                                 ):

#                                     col1, col2 = st.columns(2)

#                                     with col1:

#                                         st.write(
#                                             f"**Student ID:** {student_id}"
#                                         )

#                                         st.write(
#                                             f"**Student Code:** {student_code}"
#                                         )

#                                     with col2:

#                                         st.write(
#                                             f"**Student Name:** {student_name}"
#                                         )

#                                         status = (
#                                             "Active"
#                                             if is_active
#                                             else "Inactive"
#                                         )

#                                         st.write(
#                                             f"**Status:** {status}"
#                                         )

#                                     confirm_remove = st.checkbox(
#                                         "Confirm removing this student",
#                                         key=f"confirm_remove_{lecture_id}_{student_id}"
#                                     )

#                                     if st.button(
#                                         "Remove Student",
#                                         key=f"remove_{lecture_id}_{student_id}",
#                                         disabled=not confirm_remove
#                                     ):

#                                         try:

#                                             delete_response = api_delete(
#                                                 f"/enrollments/{student_id}/{lecture_id}"
#                                             )

#                                             if delete_response.get(
#                                                 "status"
#                                             ) == "removed":

#                                                 st.success(
#                                                     "Student removed successfully."
#                                                 )

#                                                 st.session_state[
#                                                     "enrollment_lecture_id"
#                                                 ] = None

#                                             else:

#                                                 st.error(
#                                                     delete_response.get(
#                                                         "message",
#                                                         "Enrollment could not be removed."
#                                                     )
#                                                 )

#                                         except APIError as error:

#                                             st.error(
#                                                 f"Could not remove enrollment: {error}"
#                                             )

#                     elif response.get("status") == "lecture_not_found":

#                         st.error("Lecture does not exist.")

#                     else:

#                         st.error(
#                             "Could not load enrolled students."
#                         )

#                 except APIError as error:

#                     st.error(
#                         f"Could not load lecture enrollments: {error}"
#                     )

#     # =========================================
#     # TAB 3: STUDENT ENROLLMENTS
#     # =========================================

#     with tab3:

#         st.markdown("### Lectures of a Student")

#         if not students:

#             st.info("No students found.")

#         else:

#             student_options = {
#                 (
#                     f"{student.get('full_name')} "
#                     f"— {student.get('student_code')}"
#                 ): student
#                 for student in students
#             }

#             selected_student_label = st.selectbox(
#                 "Select Student",
#                 options=list(student_options.keys()),
#                 key="view_student_enrollments"
#             )

#             selected_student = student_options[
#                 selected_student_label
#             ]

#             student_id = selected_student["id"]

#             if st.button(
#                 "Load Student Lectures",
#                 key="load_student_lectures"
#             ):

#                 st.session_state["enrollment_student_id"] = student_id

#             if st.session_state.get(
#                 "enrollment_student_id"
#             ) == student_id:

#                 try:

#                     response = api_get(
#                         f"/students/{student_id}/lectures"
#                     )

#                     if response.get("status") == "success":

#                         enrolled_lectures = response.get(
#                             "lectures", []
#                         )

#                         total_lectures = response.get(
#                             "total_lectures", 0
#                         )

#                         st.metric(
#                             "Total Enrolled Lectures",
#                             total_lectures
#                         )

#                         st.markdown("---")

#                         if not enrolled_lectures:

#                             st.info(
#                                 "This student is not enrolled in any lecture."
#                             )

#                         else:

#                             for lecture in enrolled_lectures:

#                                 lecture_id = lecture.get(
#                                     "lecture_id"
#                                 )

#                                 lecture_name = lecture.get(
#                                     "lecture_name", "Unknown"
#                                 )

#                                 course_name = lecture.get(
#                                     "course_name", "Unknown"
#                                 )

#                                 is_active = lecture.get(
#                                     "is_active", False
#                                 )

#                                 with st.expander(
#                                     f"{lecture_name} — {course_name}"
#                                 ):

#                                     st.write(
#                                         f"**Lecture ID:** {lecture_id}"
#                                     )

#                                     st.write(
#                                         f"**Lecture Name:** {lecture_name}"
#                                     )

#                                     st.write(
#                                         f"**Course:** {course_name}"
#                                     )

#                                     st.write(
#                                         f"**Date:** {format_date(lecture.get('lecture_date'))}"
#                                     )

#                                     status = (
#                                         "Active"
#                                         if is_active
#                                         else "Inactive"
#                                     )

#                                     st.write(
#                                         f"**Status:** {status}"
#                                     )

#                     elif response.get("status") == "student_not_found":

#                         st.error("Student does not exist.")

#                     else:

#                         st.error(
#                             "Could not load student enrollments."
#                         )

#                 except APIError as error:

#                     st.error(
#                         f"Could not load student lectures: {error}"
#                     )


import streamlit as st
import pandas as pd

from frontend.components.header import render_header
from frontend.services.api_client import api_get, api_post, api_delete, APIError


def get_list(response, key):
    if isinstance(response, list):
        return response
    if isinstance(response, dict):
        value = response.get(key, [])
        return value if isinstance(value, list) else []
    return []


def load_students():
    return get_list(
        api_get("/students", params={"active_only": True}),
        "students"
    )


def load_lectures():
    return get_list(
        api_get("/lectures", params={"active_only": False}),
        "lectures"
    )


def load_schedules():
    return get_list(api_get("/schedules"), "schedules")


def student_label(student):
    return (
        f"{student.get('student_code', '-')} - "
        f"{student.get('full_name', 'Unknown')}"
    )


def lecture_label(lecture):
    return (
        f"{lecture.get('lecture_name', 'Lecture')} "
        f"({lecture.get('course_name', '-')}) - "
        f"#{lecture.get('id')}"
    )


def schedule_label(schedule):
    return (
        f"{schedule.get('lecture_name', 'Schedule')} "
        f"({schedule.get('course_name', '-')}) - "
        f"#{schedule.get('id')}"
    )


def show_api_error(message, error):
    st.error(f"{message}: {error}")


def render_manual_enrollment():
    st.markdown("### Enroll Student in One Lecture")
    st.caption("Register a student in a specific lecture.")

    try:
        students = load_students()
        lectures = load_lectures()

        if not students:
            st.info("No active students found.")
            return

        if not lectures:
            st.info("No lectures found.")
            return

        student_map = {s["id"]: s for s in students}
        lecture_map = {l["id"]: l for l in lectures}

        with st.container(border=True):
            with st.form("manual_enrollment_form"):
                student_id = st.selectbox(
                    "Select Student",
                    list(student_map),
                    format_func=lambda x: student_label(student_map[x])
                )

                lecture_id = st.selectbox(
                    "Select Lecture",
                    list(lecture_map),
                    format_func=lambda x: lecture_label(lecture_map[x])
                )

                submitted = st.form_submit_button(
                    "Enroll Student",
                    type="primary",
                    use_container_width=True
                )

            if submitted:
                try:
                    result = api_post(
                        "/enrollments",
                        json={
                            "student_id": student_id,
                            "lecture_id": lecture_id
                        }
                    )

                    if result.get("status") == "success":
                        st.success("Student enrolled successfully.")
                        st.write(
                            f"Enrollment ID: "
                            f"{result.get('enrollment_id', '-')}"
                        )
                        st.rerun()
                    else:
                        st.warning(
                            result.get("message", "Enrollment not confirmed.")
                        )

                except APIError as error:
                    show_api_error("Enrollment failed", error)

    except APIError as error:
        show_api_error("Could not load enrollment data", error)


def render_schedule_enrollment():
    st.markdown("### Enroll Student in Weekly Schedule")
    st.caption(
        "One registration adds the student to future lectures "
        "generated by the selected schedule."
    )

    try:
        students = load_students()
        schedules = load_schedules()

        if not students:
            st.info("No active students found.")
            return

        if not schedules:
            st.info("No weekly schedules found.")
            return

        student_map = {s["id"]: s for s in students}
        schedule_map = {s["id"]: s for s in schedules}

        with st.container(border=True):
            with st.form("schedule_enrollment_form"):
                student_id = st.selectbox(
                    "Select Student",
                    list(student_map),
                    format_func=lambda x: student_label(student_map[x])
                )

                schedule_id = st.selectbox(
                    "Select Weekly Schedule",
                    list(schedule_map),
                    format_func=lambda x: schedule_label(schedule_map[x])
                )

                submitted = st.form_submit_button(
                    "Enroll in Weekly Schedule",
                    type="primary",
                    use_container_width=True
                )

            if submitted:
                try:
                    result = api_post(
                        f"/schedules/{schedule_id}/enrollments",
                        json={"student_id": student_id}
                    )

                    if result.get("status") == "success":
                        st.success(
                            "Student enrolled in weekly schedule successfully."
                        )
                        st.write(
                            f"Enrollment ID: "
                            f"{result.get('enrollment_id', '-')}"
                        )
                        st.rerun()
                    else:
                        st.warning(
                            result.get("message", "Enrollment not confirmed.")
                        )

                except APIError as error:
                    show_api_error("Schedule enrollment failed", error)

    except APIError as error:
        show_api_error("Could not load schedule data", error)


def render_lecture_enrollments():
    st.markdown("### Lecture Enrollments")
    st.caption("View and manage students enrolled in a specific lecture.")

    try:
        lectures = load_lectures()

        if not lectures:
            st.info("No lectures found.")
            return

        lecture_map = {l["id"]: l for l in lectures}

        lecture_id = st.selectbox(
            "Select Lecture",
            list(lecture_map),
            format_func=lambda x: lecture_label(lecture_map[x]),
            key="lecture_enrollment_selector"
        )

        if st.button("Load Lecture Students", type="primary"):
            try:
                result = api_get(f"/lectures/{lecture_id}/students")
                students = get_list(result, "students")
                st.session_state.lecture_enrollment_results = {
                    "lecture_id": lecture_id,
                    "students": students
                }
            except APIError as error:
                show_api_error("Could not load lecture students", error)

        data = st.session_state.get("lecture_enrollment_results")

        if data and data.get("lecture_id") == lecture_id:
            students = data.get("students", [])

            st.metric("Enrolled Students", len(students))

            if not students:
                st.info("No students enrolled in this lecture.")
                return

            rows = []
            for student in students:
                rows.append({
                    "Student ID": student.get("id", student.get("student_id", "-")),
                    "Student Code": student.get("student_code", "-"),
                    "Name": student.get("full_name", "-"),
                    "Email": student.get("email", "-")
                })

            st.dataframe(
                pd.DataFrame(rows),
                use_container_width=True,
                hide_index=True
            )

            st.divider()
            st.markdown("#### Remove Enrollment")

            options = {
                s.get("id", s.get("student_id")): s
                for s in students
                if s.get("id", s.get("student_id")) is not None
            }

            if options:
                remove_id = st.selectbox(
                    "Select Student to Remove",
                    list(options),
                    format_func=lambda x: student_label(options[x]),
                    key=f"remove_lecture_student_{lecture_id}"
                )

                if st.button(
                    "Remove from Lecture",
                    type="secondary",
                    key=f"remove_lecture_enrollment_{lecture_id}"
                ):
                    try:
                        api_delete(
                            f"/enrollments/{remove_id}/{lecture_id}"
                        )
                        st.success("Enrollment removed successfully.")
                        st.session_state.lecture_enrollment_results = None
                        st.rerun()
                    except APIError as error:
                        show_api_error(
                            "Could not remove enrollment", error
                        )

    except APIError as error:
        show_api_error("Could not load lectures", error)


def render_schedule_enrollments():
    st.markdown("### Weekly Schedule Enrollments")
    st.caption("View students registered in a complete weekly schedule.")

    try:
        schedules = load_schedules()

        if not schedules:
            st.info("No weekly schedules found.")
            return

        schedule_map = {s["id"]: s for s in schedules}

        schedule_id = st.selectbox(
            "Select Weekly Schedule",
            list(schedule_map),
            format_func=lambda x: schedule_label(schedule_map[x]),
            key="schedule_enrollment_selector"
        )

        if st.button("Load Schedule Students", type="primary"):
            try:
                result = api_get(
                    f"/schedules/{schedule_id}/students"
                )
                students = get_list(result, "students")

                st.session_state.schedule_enrollment_results = {
                    "schedule_id": schedule_id,
                    "students": students
                }
            except APIError as error:
                show_api_error("Could not load schedule students", error)

        data = st.session_state.get("schedule_enrollment_results")

        if data and data.get("schedule_id") == schedule_id:
            students = data.get("students", [])

            st.metric("Enrolled Students", len(students))

            if not students:
                st.info("No students enrolled in this schedule.")
                return

            rows = [{
                "Student ID": s.get("id", s.get("student_id", "-")),
                "Student Code": s.get("student_code", "-"),
                "Name": s.get("full_name", "-"),
                "Email": s.get("email", "-")
            } for s in students]

            st.dataframe(
                pd.DataFrame(rows),
                use_container_width=True,
                hide_index=True
            )

            st.divider()
            st.markdown("#### Remove Schedule Enrollment")

            options = {
                s.get("id", s.get("student_id")): s
                for s in students
                if s.get("id", s.get("student_id")) is not None
            }

            if options:
                remove_id = st.selectbox(
                    "Select Student",
                    list(options),
                    format_func=lambda x: student_label(options[x]),
                    key=f"remove_schedule_student_{schedule_id}"
                )

                if st.button(
                    "Remove from Weekly Schedule",
                    key=f"remove_schedule_enrollment_{schedule_id}"
                ):
                    try:
                        api_delete(
                            f"/schedules/{schedule_id}/enrollments/{remove_id}"
                        )
                        st.success("Schedule enrollment removed.")
                        st.session_state.schedule_enrollment_results = None
                        st.rerun()
                    except APIError as error:
                        show_api_error(
                            "Could not remove schedule enrollment", error
                        )

    except APIError as error:
        show_api_error("Could not load schedules", error)


def render_student_enrollments():
    st.markdown("### Student Enrollment History")
    st.caption("View all lectures registered for a selected student.")

    try:
        students = load_students()

        if not students:
            st.info("No active students found.")
            return

        student_map = {s["id"]: s for s in students}

        student_id = st.selectbox(
            "Select Student",
            list(student_map),
            format_func=lambda x: student_label(student_map[x]),
            key="student_enrollment_selector"
        )

        if st.button("Load Student Enrollments", type="primary"):
            try:
                result = api_get(
                    f"/students/{student_id}/lectures"
                )

                lectures = get_list(result, "lectures")
                st.session_state.student_enrollment_results = {
                    "student_id": student_id,
                    "lectures": lectures
                }

            except APIError as error:
                show_api_error(
                    "Could not load student enrollments", error
                )

        data = st.session_state.get("student_enrollment_results")

        if data and data.get("student_id") == student_id:
            lectures = data.get("lectures", [])

            st.metric("Registered Lectures", len(lectures))

            if lectures:
                rows = [{
                    "Lecture": x.get("lecture_name", "-"),
                    "Course": x.get("course_name", "-"),
                    "Date": x.get("lecture_date", "-"),
                    "Start": x.get("start_time", "-"),
                    "End": x.get("end_time", "-")
                } for x in lectures]

                st.dataframe(
                    pd.DataFrame(rows),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("This student has no lecture enrollments.")

    except APIError as error:
        show_api_error("Could not load students", error)


def render_enrollment():
    render_header(
        title="Enrollment Management",
        subtitle="Manage student registrations across lectures and weekly schedules.",
        icon="person-plus"
    )

    tabs = st.tabs([
        "Manual Enrollment",
        "Weekly Schedule",
        "Lecture Enrollments",
        "Schedule Enrollments",
        "Student History"
    ])

    with tabs[0]:
        render_manual_enrollment()

    with tabs[1]:
        render_schedule_enrollment()

    with tabs[2]:
        render_lecture_enrollments()

    with tabs[3]:
        render_schedule_enrollments()

    with tabs[4]:
        render_student_enrollments()
