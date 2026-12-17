
# import streamlit as st
# import pandas as pd

# from frontend.components.header import render_header
# from frontend.services.api_client import api_get, APIError


# # ==========================================
# # HELPERS
# # ==========================================

# def get_status_label(status):

#     labels = {
#         "present": "Present",
#         "absent": "Absent",
#         "pending": "Pending",
#         "missing_record": "Missing Record"
#     }

#     return labels.get(
#         status,
#         str(status).replace("_", " ").title()
#     )


# def display_status(status):

#     label = get_status_label(status)

#     if status == "present":
#         st.success(label)

#     elif status == "absent":
#         st.error(label)

#     elif status == "pending":
#         st.info(label)

#     else:
#         st.warning(label)


# # ==========================================
# # LECTURE REPORT
# # ==========================================

# def render_lecture_report():

#     st.markdown("## Lecture Report")

#     try:
#         response = api_get(
#             "/lectures",
#             params={"active_only": False}
#         )

#         lectures = response.get("lectures", [])

#     except APIError as error:
#         st.error(str(error))
#         return

#     if not lectures:
#         st.info("No lectures available.")
#         return

#     lecture_lookup = {
#         lecture["id"]: lecture
#         for lecture in lectures
#     }

#     lecture_ids = list(lecture_lookup.keys())

#     selected_lecture_id = st.selectbox(
#         "Select Lecture",
#         options=lecture_ids,
#         format_func=lambda lecture_id: (
#             f"{lecture_lookup[lecture_id]['lecture_name']} - "
#             f"{lecture_lookup[lecture_id]['course_name']} "
#             f"({lecture_lookup[lecture_id]['lecture_date']})"
#         ),
#         key="report_lecture_id"
#     )

#     if st.button(
#         "Generate Lecture Report",
#         type="primary",
#         use_container_width=True
#     ):

#         try:
#             with st.spinner("Loading lecture report..."):

#                 report = api_get(
#                     f"/reports/lectures/{selected_lecture_id}"
#                 )

#             st.session_state["lecture_report"] = report
#             st.session_state["lecture_report_id"] = (
#                 selected_lecture_id
#             )

#         except APIError as error:
#             st.error(str(error))
#             return

#     report = st.session_state.get("lecture_report")

#     if (
#         not report
#         or st.session_state.get("lecture_report_id")
#         != selected_lecture_id
#     ):
#         return

#     st.divider()

#     st.markdown(
#         f"### {report.get('lecture_name', 'Lecture')}"
#     )

#     st.write(
#         f"**Course:** {report.get('course_name', 'N/A')}"
#     )

#     total = report.get("total_enrolled", 0)
#     present = report.get("present", 0)
#     absent = report.get("absent", 0)
#     pending = report.get("pending", 0)

#     col1, col2, col3, col4 = st.columns(4)

#     col1.metric("Total Enrolled", total)
#     col2.metric("Present", present)
#     col3.metric("Absent", absent)
#     col4.metric("Pending", pending)

#     if total > 0:
#         attendance_percentage = (
#             present / total
#         ) * 100

#         st.progress(
#             min(attendance_percentage / 100, 1.0),
#             text=f"Attendance Rate: {attendance_percentage:.2f}%"
#         )

#     students = report.get("students", [])

#     if students:

#         st.markdown("### Students Attendance")

#         df = pd.DataFrame(students)

#         df["status"] = df["status"].apply(
#             get_status_label
#         )

#         df = df.rename(
#             columns={
#                 "student_id": "Student ID",
#                 "student_code": "Student Code",
#                 "student_name": "Student Name",
#                 "status": "Attendance Status",
#                 "check_in_time": "Check-in Time"
#             }
#         )

#         st.dataframe(
#             df,
#             use_container_width=True,
#             hide_index=True
#         )

#         csv = df.to_csv(index=False).encode("utf-8-sig")

#         st.download_button(
#             "Download Lecture Report CSV",
#             data=csv,
#             file_name=f"lecture_{selected_lecture_id}_report.csv",
#             mime="text/csv",
#             use_container_width=True
#         )

#     else:
#         st.info("No enrolled students in this lecture.")


# # ==========================================
# # STUDENT REPORT
# # ==========================================

# def render_student_report():

#     st.markdown("## Student Report")

#     try:
#         response = api_get(
#             "/students",
#             params={"active_only": False}
#         )

#         students = response.get("students", [])

#     except APIError as error:
#         st.error(str(error))
#         return

#     if not students:
#         st.info("No students available.")
#         return

#     student_lookup = {
#         student["id"]: student
#         for student in students
#     }

#     student_ids = list(student_lookup.keys())

#     selected_student_id = st.selectbox(
#         "Select Student",
#         options=student_ids,
#         format_func=lambda student_id: (
#             f"{student_lookup[student_id]['student_code']} - "
#             f"{student_lookup[student_id]['full_name']}"
#         ),
#         key="report_student_id"
#     )

#     if st.button(
#         "Generate Student Report",
#         type="primary",
#         use_container_width=True
#     ):

#         try:
#             with st.spinner("Loading student report..."):

#                 summary = api_get(
#                     f"/reports/students/{selected_student_id}/summary"
#                 )

#                 history = api_get(
#                     f"/reports/students/{selected_student_id}"
#                 )

#             st.session_state["student_summary"] = summary
#             st.session_state["student_history"] = history
#             st.session_state["student_report_id"] = (
#                 selected_student_id
#             )

#         except APIError as error:
#             st.error(str(error))
#             return

#     summary = st.session_state.get("student_summary")
#     history = st.session_state.get("student_history")

#     if (
#         not summary
#         or not history
#         or st.session_state.get("student_report_id")
#         != selected_student_id
#     ):
#         return

#     st.divider()

#     st.markdown(
#         f"### {summary.get('student_name', 'Student')}"
#     )

#     st.write(
#         f"**Student Code:** {summary.get('student_code', 'N/A')}"
#     )

#     col1, col2, col3, col4 = st.columns(4)

#     col1.metric(
#         "Total Enrollments",
#         summary.get("total_enrollments", 0)
#     )

#     col2.metric(
#         "Present",
#         summary.get("present", 0)
#     )

#     col3.metric(
#         "Absent",
#         summary.get("absent", 0)
#     )

#     col4.metric(
#         "Pending",
#         summary.get("pending", 0)
#     )

#     percentage = summary.get(
#         "attendance_percentage",
#         0
#     )

#     st.progress(
#         min(percentage / 100, 1.0),
#         text=f"Attendance Percentage: {percentage:.2f}%"
#     )

#     lectures = history.get("lectures", [])

#     if lectures:

#         st.markdown("### Attendance History")

#         df = pd.DataFrame(lectures)

#         df["status"] = df["status"].apply(
#             get_status_label
#         )

#         df = df.rename(
#             columns={
#                 "lecture_id": "Lecture ID",
#                 "lecture_name": "Lecture Name",
#                 "course_name": "Course Name",
#                 "lecture_date": "Lecture Date",
#                 "status": "Attendance Status",
#                 "check_in_time": "Check-in Time"
#             }
#         )

#         st.dataframe(
#             df,
#             use_container_width=True,
#             hide_index=True
#         )

#         csv = df.to_csv(index=False).encode("utf-8-sig")

#         st.download_button(
#             "Download Student Report CSV",
#             data=csv,
#             file_name=f"student_{selected_student_id}_report.csv",
#             mime="text/csv",
#             use_container_width=True
#         )

#     else:
#         st.info("No attendance history available.")


# # ==========================================
# # MAIN REPORTS PAGE
# # ==========================================

# def render_reports():

#     render_header(
#         title="Attendance Reports",
#         subtitle="View lecture and student attendance reports.",
#         icon="📈"
#     )

#     lecture_tab, student_tab = st.tabs(
#         [
#             "📚 Lecture Reports",
#             "👨‍🎓 Student Reports"
#         ]
#     )

#     with lecture_tab:
#         render_lecture_report()

#     with student_tab:
#         render_student_report()



import streamlit as st
import pandas as pd

from frontend.components.header import render_header
from frontend.services.api_client import api_get, APIError


def get_status_label(status):
    labels = {
        "present": "Present",
        "absent": "Absent",
        "pending": "Pending",
        "missing_record": "Missing Record"
    }
    return labels.get(str(status).lower(), str(status or "Unknown").title())


def display_status(value):
    return get_status_label(value)


def show_metrics(data, student=False):
    if student:
        columns = st.columns(5)
        values = [
            ("Total Lectures", data.get("total_enrollments", 0)),
            ("Present", data.get("present", 0)),
            ("Absent", data.get("absent", 0)),
            ("Pending", data.get("pending", 0)),
            ("Attendance", f'{data.get("attendance_percentage", 0):.1f}%')
        ]
    else:
        columns = st.columns(4)
        values = [
            ("Enrolled", data.get("total_enrolled", 0)),
            ("Present", data.get("present", 0)),
            ("Absent", data.get("absent", 0)),
            ("Pending", data.get("pending", 0))
        ]

    for column, (label, value) in zip(columns, values):
        column.metric(label, value)


def download_csv(data, filename):
    if not data:
        st.info("No records available for export.")
        return

    csv = pd.DataFrame(data).to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        "Download CSV Report",
        data=csv,
        file_name=filename,
        mime="text/csv",
        type="primary"
    )


def render_lecture_report():
    st.markdown("### Lecture Attendance Report")

    try:
        response = api_get("/lectures", params={"active_only": False})
        lectures = response.get("lectures", [])

        if not lectures:
            st.info("No lectures available.")
            return

        lookup = {item["id"]: item for item in lectures}
        lecture_ids = list(lookup)

        selected_id = st.selectbox(
            "Select Lecture",
            lecture_ids,
            format_func=lambda x: (
                f'{lookup[x].get("lecture_name", "-")} | '
                f'{lookup[x].get("course_name", "-")} | '
                f'{lookup[x].get("lecture_date", "-")}'
            ),
            key="report_lecture_id"
        )

        if st.button("Generate Lecture Report", type="primary"):
            st.session_state["lecture_report_id"] = selected_id

        report_id = st.session_state.get("lecture_report_id")

        if report_id is None:
            return

        report = api_get(f"/reports/lectures/{report_id}")

        st.divider()
        st.markdown(f"#### {report.get('lecture_name', 'Lecture Report')}")
        st.caption(report.get("course_name", ""))

        show_metrics(report)

        students = report.get("students", [])

        if students:
            rows = [
                {
                    "Student ID": item.get("student_id"),
                    "Student Code": item.get("student_code", "-"),
                    "Student Name": item.get("student_name", "-"),
                    "Status": get_status_label(item.get("status")),
                    "Check-in Time": item.get("check_in_time") or "-"
                }
                for item in students
            ]

            st.markdown("#### Student Attendance")
            st.dataframe(
                pd.DataFrame(rows),
                use_container_width=True,
                hide_index=True
            )

            download_csv(
                rows,
                f"lecture_{report_id}_report.csv"
            )
        else:
            st.info("No student records found for this lecture.")

    except APIError as error:
        st.error(f"Could not generate lecture report: {error}")


def render_student_report():
    st.markdown("### Student Attendance Report")

    try:
        response = api_get("/students", params={"active_only": False})
        students = response.get("students", [])

        if not students:
            st.info("No students available.")
            return

        lookup = {item["id"]: item for item in students}
        student_ids = list(lookup)

        selected_id = st.selectbox(
            "Select Student",
            student_ids,
            format_func=lambda x: (
                f'{lookup[x].get("student_code", "-")} | '
                f'{lookup[x].get("full_name", "-")}'
            ),
            key="report_student_id"
        )

        if st.button("Generate Student Report", type="primary"):
            st.session_state["student_report_id"] = selected_id

        report_id = st.session_state.get("student_report_id")

        if report_id is None:
            return

        summary = api_get(
            f"/reports/students/{report_id}/summary"
        )
        history = api_get(
            f"/reports/students/{report_id}"
        )

        st.divider()
        st.markdown(f'#### {summary.get("student_name", "Student")}')
        st.caption(f'Code: {summary.get("student_code", "-")}')

        show_metrics(summary, student=True)

        lectures = history.get("lectures", [])

        if lectures:
            rows = [
                {
                    "Lecture ID": item.get("lecture_id"),
                    "Lecture": item.get("lecture_name", "-"),
                    "Course": item.get("course_name", "-"),
                    "Date": item.get("lecture_date", "-"),
                    "Status": get_status_label(item.get("status")),
                    "Check-in Time": item.get("check_in_time") or "-"
                }
                for item in lectures
            ]

            st.markdown("#### Attendance History")
            st.dataframe(
                pd.DataFrame(rows),
                use_container_width=True,
                hide_index=True
            )

            download_csv(
                rows,
                f"student_{report_id}_report.csv"
            )
        else:
            st.info("No attendance history found.")

    except APIError as error:
        st.error(f"Could not generate student report: {error}")


def render_reports():
    render_header(
        title="Reports & Analytics",
        subtitle="Review attendance performance and export detailed reports.",
        icon="bar-chart"
    )

    lecture_tab, student_tab = st.tabs([
        "Lecture Reports",
        "Student Reports"
    ])

    with lecture_tab:
        render_lecture_report()

    with student_tab:
        render_student_report()