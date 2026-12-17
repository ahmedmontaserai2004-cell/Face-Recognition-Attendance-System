
# import streamlit as st

# from frontend.components.header import render_header
# from frontend.services.api_client import api_get, api_post, APIError


# # =====================================================
# # 1. RECOGNITION RESULT
# # =====================================================

# def render_recognition_result(result):

#     recognition = result.get("recognition", {})
#     attendance = result.get("attendance") or {}

#     st.divider()
#     st.markdown("### Recognition Result")

#     if recognition.get("status") != "recognized":

#         st.warning("No recognized student found.")

#         message = recognition.get("message")

#         if message:
#             st.caption(message)

#         return

#     student_name = recognition.get(
#         "student_name",
#         "Unknown Student"
#     )

#     student_code = recognition.get(
#         "student_code",
#         "N/A"
#     )

#     similarity = recognition.get("similarity")

#     col1, col2 = st.columns([2, 1])

#     with col1:

#         st.success("Face recognized successfully!")

#         st.markdown(f"#### 👨‍🎓 {student_name}")

#         st.caption(f"Student Code: {student_code}")

#     with col2:

#         if similarity is not None:

#             st.metric(
#                 "Similarity",
#                 f"{similarity * 100:.2f}%"
#             )

#     st.markdown("#### Attendance Status")

#     attendance_status = attendance.get("status")

#     if attendance_status == "present":

#         st.success("✅ Attendance recorded successfully.")

#     elif attendance_status == "already_marked":

#         st.info("ℹ️ Attendance was already recorded.")

#     elif attendance_status == "not_enrolled":

#         st.error(
#             "This student is not enrolled in the selected lecture."
#         )

#     elif attendance_status:

#         st.warning(
#             f"Attendance status: "
#             f"{attendance_status.replace('_', ' ').title()}"
#         )

#         message = attendance.get("message")

#         if message:
#             st.caption(message)

#     else:

#         st.warning("Attendance could not be recorded.")

#         message = attendance.get("message")

#         if message:
#             st.caption(message)


# # =====================================================
# # 2. LOAD ATTENDANCE
# # =====================================================

# def load_attendance_records(lecture_id):

#     response = api_get(
#         f"/lectures/{lecture_id}/attendance"
#     )

#     return response.get("attendance", [])


# # =====================================================
# # 3. LIVE ATTENDANCE
# # =====================================================

# def render_live_attendance():

#     render_header(
#         title="Live Attendance",
#         subtitle="Recognize students and record lecture attendance.",
#         icon="📷"
#     )

#     # ==========================================
#     # LOAD ACTIVE LECTURES
#     # ==========================================

#     st.markdown("### Select Lecture")

#     try:

#         response = api_get(
#             "/lectures",
#             params={"active_only": True}
#         )

#         lectures = response.get("lectures", [])

#     except APIError as error:

#         st.error(str(error))
#         return

#     if not lectures:

#         st.warning("No active lectures available.")
#         return

#     lecture_lookup = {
#         lecture["id"]: lecture
#         for lecture in lectures
#     }

#     lecture_ids = list(lecture_lookup.keys())

#     selected_lecture_id = st.selectbox(
#         "Choose Lecture",
#         options=lecture_ids,
#         format_func=lambda lecture_id: (
#             f"{lecture_lookup[lecture_id]['lecture_name']} - "
#             f"{lecture_lookup[lecture_id]['course_name']} "
#             f"({lecture_lookup[lecture_id]['lecture_date']})"
#         ),
#         key="live_attendance_lecture"
#     )

#     selected_lecture = lecture_lookup[selected_lecture_id]

#     # ==========================================
#     # LECTURE INFORMATION
#     # ==========================================

#     st.divider()

#     st.markdown("### Lecture Information")

#     col1, col2, col3 = st.columns(3)

#     with col1:

#         st.metric("Lecture ID", selected_lecture["id"])

#     with col2:

#         st.metric("Course", selected_lecture["course_name"])

#     with col3:

#         st.metric("Date", str(selected_lecture["lecture_date"]))

#     st.write(
#         f"**Lecture:** {selected_lecture['lecture_name']}"
#     )

#     st.write(
#         f"**Time:** {selected_lecture['start_time']} - "
#         f"{selected_lecture['end_time']}"
#     )

#     # ==========================================
#     # CAMERA
#     # ==========================================

#     st.divider()

#     st.markdown("### Face Recognition")

#     st.info(
#         "Capture a clear image with one student facing the camera."
#     )

#     captured_image = st.camera_input(
#         "Capture Student Face",
#         key=f"attendance_camera_{selected_lecture_id}"
#     )

#     # ==========================================
#     # RECOGNIZE AND MARK ATTENDANCE
#     # ==========================================

#     if captured_image is not None:

#         if st.button(
#             "🔍 Recognize & Mark Attendance",
#             type="primary",
#             use_container_width=True,
#             key="recognize_attendance_button"
#         ):

#             try:

#                 image_bytes = captured_image.getvalue()

#                 files = {
#                     "file": (
#                         captured_image.name or "attendance.jpg",
#                         image_bytes,
#                         captured_image.type or "image/jpeg"
#                     )
#                 }

#                 with st.spinner(
#                     "Recognizing face and recording attendance..."
#                 ):

#                     result = api_post(
#                         f"/attendance/recognize/{selected_lecture_id}",
#                         files=files
#                     )

#                 st.session_state["last_attendance_result"] = result

#                 st.session_state["last_attendance_lecture"] = (
#                     selected_lecture_id
#                 )

#                 # Force attendance to reload
#                 st.session_state.pop(
#                     "current_attendance_lecture",
#                     None
#                 )

#                 st.rerun()

#             except APIError as error:

#                 st.error(str(error))

#     # ==========================================
#     # DISPLAY LAST RESULT
#     # ==========================================

#     if (
#         st.session_state.get("last_attendance_lecture")
#         == selected_lecture_id
#         and st.session_state.get("last_attendance_result")
#     ):

#         render_recognition_result(
#             st.session_state["last_attendance_result"]
#         )

#     # ==========================================
#     # ATTENDANCE TABLE
#     # ==========================================

#     st.divider()

#     st.markdown("### Current Lecture Attendance")

#     # Refresh button
#     if st.button(
#         "🔄 Refresh Attendance",
#         key="refresh_attendance_button",
#         type="primary",
#         use_container_width=True
#     ):

#         try:

#             with st.spinner("Refreshing attendance..."):

#                 records = load_attendance_records(
#                     selected_lecture_id
#                 )

#                 st.session_state[
#                     "current_attendance_records"
#                 ] = records

#                 st.session_state[
#                     "current_attendance_lecture"
#                 ] = selected_lecture_id

#             st.success("Attendance refreshed successfully!")

#         except APIError as error:

#             st.error(str(error))

#     # ==========================================
#     # INITIAL LOAD / LECTURE CHANGE
#     # ==========================================

#     if (
#         "current_attendance_records" not in st.session_state
#         or st.session_state.get("current_attendance_lecture")
#         != selected_lecture_id
#     ):

#         try:

#             records = load_attendance_records(
#                 selected_lecture_id
#             )

#             st.session_state[
#                 "current_attendance_records"
#             ] = records

#             st.session_state[
#                 "current_attendance_lecture"
#             ] = selected_lecture_id

#         except APIError as error:

#             st.error(str(error))
#             return

#     # ==========================================
#     # DISPLAY RECORDS
#     # ==========================================

#     records = st.session_state.get(
#         "current_attendance_records",
#         []
#     )

#     if records:

#         st.metric(
#             "Total Attendance Records",
#             len(records)
#         )

#         st.dataframe(
#             records,
#             use_container_width=True,
#             hide_index=True
#         )

#     else:

#         st.info(
#             "No attendance records for this lecture yet."
#         )




import streamlit as st
import pandas as pd

from frontend.components.header import render_header
from frontend.services.api_client import api_get, api_post, APIError


def load_attendance_records(lecture_id):
    response = api_get(f"/lectures/{lecture_id}/attendance")
    return response.get("attendance", [])


def render_recognition_result(result):
    recognition = result.get("recognition", {})
    attendance = result.get("attendance") or {}

    st.markdown("### Recognition Result")

    if recognition.get("status") != "recognized":
        st.warning("No recognized student found.")
        if recognition.get("message"):
            st.caption(recognition["message"])
        return

    with st.container(border=True):
        c1, c2 = st.columns([3, 1])

        with c1:
            st.success("Face recognized successfully")
            st.markdown(
                f"### {recognition.get('student_name', 'Unknown Student')}"
            )
            st.caption(
                f"Student Code: {recognition.get('student_code', 'N/A')}"
            )

        with c2:
            similarity = recognition.get("similarity")
            if similarity is not None:
                st.metric("Similarity", f"{similarity * 100:.2f}%")

        st.divider()
        st.markdown("#### Attendance Status")

        status = attendance.get("status")

        if status == "present":
            st.success("Attendance recorded successfully.")
        elif status == "already_marked":
            st.info("Attendance was already recorded.")
        elif status == "not_enrolled":
            st.error("Student is not enrolled in this lecture.")
        elif status:
            st.warning(status.replace("_", " ").title())
        else:
            st.warning("Attendance could not be recorded.")

        if attendance.get("message"):
            st.caption(attendance["message"])


def render_lecture_information(lecture):
    with st.container(border=True):
        st.markdown("#### Lecture Information")

        st.markdown(f"### {lecture.get('lecture_name', '-')}")
        st.caption(lecture.get("course_name", "-"))

        c1, c2 = st.columns(2)
        c1.metric("Lecture ID", lecture.get("id", "-"))
        c2.metric("Date", str(lecture.get("lecture_date", "-")))

        st.write(
            f"**Time:** {lecture.get('start_time', '-')} - "
            f"{lecture.get('end_time', '-')}"
        )


def render_attendance_table(records):
    if not records:
        st.info("No attendance records for this lecture yet.")
        return

    st.metric("Total Attendance Records", len(records))

    try:
        df = pd.DataFrame(records)
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )
    except Exception:
        st.write(records)


def render_live_attendance():
    render_header(
        title="Live Attendance",
        subtitle="Real-time face recognition and automated attendance tracking.",
        icon="camera-video"
    )

    st.markdown("### 01 · Select Active Lecture")

    try:
        response = api_get(
            "/lectures",
            params={"active_only": True}
        )
        lectures = response.get("lectures", [])

    except APIError as error:
        st.error(f"Could not load lectures: {error}")
        return

    if not lectures:
        st.warning("No active lectures available.")
        return

    lookup = {lecture["id"]: lecture for lecture in lectures}
    lecture_ids = list(lookup)

    selected_id = st.selectbox(
        "Choose Lecture",
        lecture_ids,
        format_func=lambda lecture_id: (
            f"{lookup[lecture_id].get('lecture_name', '-')} | "
            f"{lookup[lecture_id].get('course_name', '-')} | "
            f"{lookup[lecture_id].get('lecture_date', '-')}"
        ),
        key="live_attendance_lecture"
    )

    lecture = lookup[selected_id]

    if st.session_state.get("last_attendance_lecture") != selected_id:
        st.session_state.pop("last_attendance_result", None)

    st.divider()

    st.markdown("### 02 · Attendance Workspace")

    camera_col, info_col = st.columns([1.4, 1])

    with info_col:
        render_lecture_information(lecture)

        st.markdown("#### Recognition Instructions")
        st.info(
            "Position one student in front of the camera. "
            "Ensure good lighting and a clear face image."
        )

    with camera_col:
        with st.container(border=True):
            st.markdown("#### Face Recognition Camera")

            captured_image = st.camera_input(
                "Capture Student Face",
                key=f"attendance_camera_{selected_id}"
            )

            if captured_image:
                st.success("Image captured successfully.")

                if st.button(
                    "Recognize & Mark Attendance",
                    type="primary",
                    use_container_width=True,
                    key="recognize_attendance_button"
                ):
                    try:
                        files = {
                            "file": (
                                captured_image.name or "attendance.jpg",
                                captured_image.getvalue(),
                                captured_image.type or "image/jpeg"
                            )
                        }

                        with st.spinner(
                            "Recognizing face and recording attendance..."
                        ):
                            result = api_post(
                                f"/attendance/recognize/{selected_id}",
                                files=files
                            )

                        st.session_state.last_attendance_result = result
                        st.session_state.last_attendance_lecture = selected_id
                        st.session_state.pop(
                            "current_attendance_lecture", None
                        )
                        st.rerun()

                    except APIError as error:
                        st.error(f"Recognition failed: {error}")

    st.divider()

    if (
        st.session_state.get("last_attendance_lecture") == selected_id
        and st.session_state.get("last_attendance_result")
    ):
        render_recognition_result(
            st.session_state.last_attendance_result
        )

    st.divider()

    st.markdown("### 03 · Current Lecture Attendance")

    refresh_col, count_col = st.columns([1, 2])

    with refresh_col:
        refresh = st.button(
            "Refresh Attendance",
            type="primary",
            use_container_width=True
        )

    if (
        refresh
        or st.session_state.get("current_attendance_lecture") != selected_id
        or "current_attendance_records" not in st.session_state
    ):
        try:
            with st.spinner("Loading attendance records..."):
                records = load_attendance_records(selected_id)

            st.session_state.current_attendance_records = records
            st.session_state.current_attendance_lecture = selected_id

            if refresh:
                st.success("Attendance updated.")

        except APIError as error:
            st.error(f"Could not load attendance: {error}")
            return

    records = st.session_state.get("current_attendance_records", [])

    with count_col:
        st.metric("Total Attendance Records", len(records))

    render_attendance_table(records)
