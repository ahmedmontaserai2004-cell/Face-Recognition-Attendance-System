
# import streamlit as st
# from datetime import date, time, datetime

# from frontend.components.header import render_header
# from frontend.services.api_client import (
#     api_get,
#     api_post,
#     api_put,
#     APIError
# )


# # =============================================
# # HELPER FUNCTIONS
# # =============================================

# def load_lectures():

#     try:
#         response = api_get(
#             "/lectures",
#             params={"active_only": False}
#         )

#         if not isinstance(response, dict):
#             st.error("Unexpected response format from backend.")
#             return []

#         if response.get("status") != "success":
#             st.error("Could not load lectures.")
#             return []

#         return response.get("lectures", [])

#     except APIError as error:
#         st.error(f"Could not load lectures: {error}")
#         return []


# def format_time(value):

#     if not value:
#         return "N/A"

#     try:
#         return datetime.strptime(
#             str(value)[:8],
#             "%H:%M:%S"
#         ).strftime("%I:%M %p")

#     except ValueError:
#         try:
#             return datetime.strptime(
#                 str(value)[:5],
#                 "%H:%M"
#             ).strftime("%I:%M %p")
#         except ValueError:
#             return str(value)


# def format_date(value):

#     if not value:
#         return "N/A"

#     try:
#         return date.fromisoformat(
#             str(value)[:10]
#         ).strftime("%d %b %Y")

#     except ValueError:
#         return str(value)


# def render_lecture_details(lecture):

#     st.markdown("### Lecture Information")

#     col1, col2 = st.columns(2)

#     with col1:

#         st.write("**Lecture ID**")
#         st.write(lecture.get("id", "N/A"))

#         st.write("**Lecture Name**")
#         st.write(lecture.get("lecture_name", "N/A"))

#         st.write("**Course Name**")
#         st.write(lecture.get("course_name", "N/A"))

#     with col2:

#         st.write("**Lecture Date**")
#         st.write(format_date(lecture.get("lecture_date")))

#         st.write("**Start Time**")
#         st.write(format_time(lecture.get("start_time")))

#         st.write("**End Time**")
#         st.write(format_time(lecture.get("end_time")))

#     st.write("**Status**")

#     if lecture.get("is_active"):
#         st.success("Active")
#     else:
#         st.warning("Inactive")


# # =============================================
# # MAIN LECTURES PAGE
# # =============================================

# def render_lectures():

#     render_header(
#         title="Lectures Management",
#         subtitle="Create, view and update academic lectures.",
#         icon="📚"
#     )

#     tab1, tab2 = st.tabs([
#         "All Lectures",
#         "Create Lecture"
#     ])

#     # =========================================
#     # ALL LECTURES
#     # =========================================

#     with tab1:

#         st.markdown("### Lecture Directory")

#         if st.button("Refresh Lectures"):
#             st.rerun()

#         lectures = load_lectures()

#         total_lectures = len(lectures)

#         active_lectures = sum(
#             1 for lecture in lectures
#             if lecture.get("is_active", False)
#         )

#         inactive_lectures = (
#             total_lectures - active_lectures
#         )

#         col1, col2, col3 = st.columns(3)

#         col1.metric("Total Lectures", total_lectures)
#         col2.metric("Active Lectures", active_lectures)
#         col3.metric("Inactive Lectures", inactive_lectures)

#         st.markdown("---")

#         if not lectures:

#             st.info("No lectures found.")

#         else:

#             for lecture in lectures:

#                 lecture_id = lecture.get("id")

#                 lecture_name = lecture.get(
#                     "lecture_name", "Unknown"
#                 )

#                 course_name = lecture.get(
#                     "course_name", "Unknown"
#                 )

#                 is_active = lecture.get(
#                     "is_active", False
#                 )

#                 with st.expander(
#                     f"{lecture_name} — {course_name} (ID: {lecture_id})"
#                 ):

#                     col1, col2 = st.columns(2)

#                     with col1:

#                         st.write(f"**Lecture ID:** {lecture_id}")

#                         st.write(
#                             f"**Lecture Name:** {lecture_name}"
#                         )

#                         st.write(
#                             f"**Course:** {course_name}"
#                         )

#                     with col2:

#                         st.write(
#                             f"**Date:** {format_date(lecture.get('lecture_date'))}"
#                         )

#                         st.write(
#                             f"**Start:** {format_time(lecture.get('start_time'))}"
#                         )

#                         st.write(
#                             f"**End:** {format_time(lecture.get('end_time'))}"
#                         )

#                         status = (
#                             "Active" if is_active else "Inactive"
#                         )

#                         st.write(f"**Status:** {status}")

#             # =================================
#             # UPDATE LECTURE
#             # =================================

#             st.markdown("---")

#             st.markdown("### Update Lecture")

#             lecture_options = {
#                 f"{item.get('lecture_name')} — ID {item.get('id')}":
#                 item
#                 for item in lectures
#             }

#             selected_label = st.selectbox(
#                 "Select lecture to update",
#                 options=list(lecture_options.keys())
#             )

#             selected_lecture = lecture_options[selected_label]

#             lecture_id = selected_lecture["id"]

#             with st.form("update_lecture_form"):

#                 new_name = st.text_input(
#                     "Lecture Name",
#                     value=selected_lecture.get(
#                         "lecture_name", ""
#                     )
#                 )

#                 new_course = st.text_input(
#                     "Course Name",
#                     value=selected_lecture.get(
#                         "course_name", ""
#                     )
#                 )

#                 current_date = date.fromisoformat(
#                     str(selected_lecture["lecture_date"])[:10]
#                 )

#                 current_start = time.fromisoformat(
#                     str(selected_lecture["start_time"])
#                 )

#                 current_end = time.fromisoformat(
#                     str(selected_lecture["end_time"])
#                 )

#                 new_date = st.date_input(
#                     "Lecture Date",
#                     value=current_date
#                 )

#                 new_start = st.time_input(
#                     "Start Time",
#                     value=current_start
#                 )

#                 new_end = st.time_input(
#                     "End Time",
#                     value=current_end
#                 )

#                 update_submitted = st.form_submit_button(
#                     "Update Lecture"
#                 )

#             if update_submitted:

#                 if not new_name.strip() or not new_course.strip():

#                     st.error(
#                         "Lecture Name and Course Name are required."
#                     )

#                 elif new_end <= new_start:

#                     st.error(
#                         "End time must be after start time."
#                     )

#                 else:

#                     payload = {
#                         "lecture_name": new_name.strip(),
#                         "course_name": new_course.strip(),
#                         "lecture_date": new_date.isoformat(),
#                         "start_time": new_start.isoformat(),
#                         "end_time": new_end.isoformat()
#                     }

#                     try:

#                         response = api_put(
#                             f"/lectures/{lecture_id}",
#                             json=payload
#                         )

#                         if response.get("status") == "updated":

#                             st.success(
#                                 "Lecture updated successfully!"
#                             )

#                             st.rerun()

#                         else:

#                             st.error(
#                                 "Could not update lecture."
#                             )

#                     except APIError as error:

#                         st.error(
#                             f"Could not update lecture: {error}"
#                         )

#     # =========================================
#     # CREATE LECTURE
#     # =========================================

#     with tab2:

#         st.markdown("### Create New Lecture")

#         with st.form("create_lecture_form"):

#             lecture_name = st.text_input(
#                 "Lecture Name *",
#                 placeholder="Example: Lecture 2"
#             )

#             course_name = st.text_input(
#                 "Course Name *",
#                 placeholder="Example: Machine Learning"
#             )

#             lecture_date = st.date_input(
#                 "Lecture Date",
#                 value=date.today()
#             )

#             col1, col2 = st.columns(2)

#             with col1:

#                 start_time = st.time_input(
#                     "Start Time",
#                     value=time(9, 0),
#                     key="create_start_time"
#                 )

#             with col2:

#                 end_time = st.time_input(
#                     "End Time",
#                     value=time(11, 0),
#                     key="create_end_time"
#                 )

#             create_submitted = st.form_submit_button(
#                 "Create Lecture"
#             )

#         if create_submitted:

#             if not lecture_name.strip() or not course_name.strip():

#                 st.error(
#                     "Lecture Name and Course Name are required."
#                 )

#             elif end_time <= start_time:

#                 st.error(
#                     "End time must be after start time."
#                 )

#             else:

#                 payload = {
#                     "lecture_name": lecture_name.strip(),
#                     "course_name": course_name.strip(),
#                     "lecture_date": lecture_date.isoformat(),
#                     "start_time": start_time.isoformat(),
#                     "end_time": end_time.isoformat()
#                 }

#                 try:

#                     response = api_post(
#                         "/lectures",
#                         json=payload
#                     )

#                     if response.get("status") == "created":

#                         lecture = response.get("lecture", {})

#                         st.success(
#                             "Lecture created successfully!"
#                         )

#                         st.divider()

#                         render_lecture_details(lecture)

#                     else:

#                         st.error(
#                             "Could not create lecture."
#                         )

#                 except APIError as error:

#                     st.error(
#                         f"Could not create lecture: {error}"
#                     )



import streamlit as st
from datetime import date, time, datetime

from frontend.components.header import render_header
from frontend.services.api_client import api_get, api_post, api_put, APIError


DAYS = [
    "Monday", "Tuesday", "Wednesday", "Thursday",
    "Friday", "Saturday", "Sunday"
]


def format_date(value):
    try:
        return datetime.fromisoformat(str(value)).strftime("%d %b %Y")
    except (ValueError, TypeError):
        return str(value or "-")


def format_time(value):
    try:
        return datetime.strptime(str(value)[:5], "%H:%M").strftime("%I:%M %p")
    except (ValueError, TypeError):
        return str(value or "-")


def load_lectures():
    return api_get(
        "/lectures",
        params={"active_only": False}
    ).get("lectures", [])


def load_schedules():
    return api_get("/schedules").get("schedules", [])


def render_lecture_details(lecture):
    c1, c2 = st.columns(2)
    c1.write(f"**Course:** {lecture.get('course_name', '-')}")
    c1.write(f"**Date:** {format_date(lecture.get('lecture_date'))}")
    c2.write(f"**Start:** {format_time(lecture.get('start_time'))}")
    c2.write(f"**End:** {format_time(lecture.get('end_time'))}")


def render_all_lectures():
    st.markdown("### Lecture Directory")

    if st.button("Refresh Lectures", icon=":material/refresh:"):
        st.rerun()

    try:
        lectures = load_lectures()
        if not isinstance(lectures, list):
            lectures = []

        total = len(lectures)
        active = sum(bool(x.get("is_active")) for x in lectures)

        c1, c2, c3 = st.columns(3)
        c1.metric("Total Lectures", total)
        c2.metric("Active", active)
        c3.metric("Inactive", total - active)

        st.divider()

        if not lectures:
            st.info("No lectures found.")
            return

        search = st.text_input(
            "Search Lectures",
            placeholder="Search by lecture or course name..."
        ).lower().strip()

        filtered = [
            x for x in lectures
            if search in str(x.get("lecture_name", "")).lower()
            or search in str(x.get("course_name", "")).lower()
        ]

        st.caption(f"{len(filtered)} lectures found")

        for lecture in filtered:
            lecture_id = lecture.get("id")
            name = lecture.get("lecture_name", "Untitled Lecture")
            active_status = bool(lecture.get("is_active"))

            with st.expander(f"{name}  ·  #{lecture_id}"):
                render_lecture_details(lecture)

                if active_status:
                    st.success("Active")
                else:
                    st.warning("Inactive")

                with st.form(f"edit_lecture_{lecture_id}"):
                    st.markdown("#### Edit Lecture")

                    c1, c2 = st.columns(2)
                    with c1:
                        new_name = st.text_input(
                            "Lecture Name",
                            value=str(name),
                            key=f"name_{lecture_id}"
                        )
                        new_course = st.text_input(
                            "Course Name",
                            value=str(lecture.get("course_name", "")),
                            key=f"course_{lecture_id}"
                        )

                    with c2:
                        try:
                            current_date = date.fromisoformat(
                                str(lecture.get("lecture_date"))[:10]
                            )
                        except (ValueError, TypeError):
                            current_date = date.today()

                        new_date = st.date_input(
                            "Lecture Date",
                            value=current_date,
                            key=f"date_{lecture_id}"
                        )

                        def parse_time(value):
                            try:
                                return time.fromisoformat(str(value))
                            except (ValueError, TypeError):
                                return time(10, 0)

                        new_start = st.time_input(
                            "Start Time",
                            value=parse_time(lecture.get("start_time")),
                            key=f"start_{lecture_id}"
                        )
                        new_end = st.time_input(
                            "End Time",
                            value=parse_time(lecture.get("end_time")),
                            key=f"end_{lecture_id}"
                        )

                    if st.form_submit_button(
                        "Save Changes",
                        type="primary",
                        use_container_width=True
                    ):
                        if not new_name.strip() or not new_course.strip():
                            st.warning("Lecture and course names are required.")
                        elif new_end <= new_start:
                            st.warning("End time must be after start time.")
                        else:
                            payload = {
                                "lecture_name": new_name.strip(),
                                "course_name": new_course.strip(),
                                "lecture_date": new_date.isoformat(),
                                "start_time": new_start.strftime("%H:%M:%S"),
                                "end_time": new_end.strftime("%H:%M:%S")
                            }

                            try:
                                result = api_put(
                                    f"/lectures/{lecture_id}",
                                    json=payload
                                )
                                if result.get("status") == "updated":
                                    st.success("Lecture updated.")
                                    st.rerun()
                                else:
                                    st.error("Lecture update was not confirmed.")
                            except APIError as error:
                                st.error(f"Update failed: {error}")

    except APIError as error:
        st.error(f"Could not load lectures: {error}")


def render_create_lecture():
    st.markdown("### Create Manual Lecture")
    st.caption("Create a single lecture with a specific date and time.")

    with st.container(border=True):
        with st.form("create_lecture_form"):
            c1, c2 = st.columns(2)

            with c1:
                name = st.text_input(
                    "Lecture Name *",
                    placeholder="e.g. Introduction to ML"
                )
                course = st.text_input(
                    "Course Name *",
                    placeholder="e.g. Artificial Intelligence"
                )
                lecture_date = st.date_input(
                    "Lecture Date",
                    value=date.today()
                )

            with c2:
                start = st.time_input(
                    "Start Time",
                    value=time(10, 0)
                )
                end = st.time_input(
                    "End Time",
                    value=time(12, 0)
                )

            submitted = st.form_submit_button(
                "Create Lecture",
                type="primary",
                use_container_width=True
            )

        if submitted:
            if not name.strip() or not course.strip():
                st.warning("Lecture and course names are required.")
            elif end <= start:
                st.warning("End time must be after start time.")
            else:
                payload = {
                    "lecture_name": name.strip(),
                    "course_name": course.strip(),
                    "lecture_date": lecture_date.isoformat(),
                    "start_time": start.strftime("%H:%M:%S"),
                    "end_time": end.strftime("%H:%M:%S")
                }

                try:
                    result = api_post("/lectures", json=payload)
                    st.success("Lecture created successfully.")

                    lecture = result.get("lecture", result)
                    if isinstance(lecture, dict):
                        render_lecture_details(lecture)

                except APIError as error:
                    st.error(f"Could not create lecture: {error}")


def render_weekly_schedules():
    st.markdown("### Weekly Schedules")
    st.caption(
        "Create recurring weekly lectures over a selected date range."
    )

    create_tab, list_tab = st.tabs([
        "Create Schedule",
        "All Schedules"
    ])

    with create_tab:
        with st.container(border=True):
            with st.form("create_weekly_schedule"):
                c1, c2 = st.columns(2)

                with c1:
                    lecture_name = st.text_input(
                        "Lecture Name *",
                        placeholder="e.g. Machine Learning"
                    )
                    course_name = st.text_input(
                        "Course Name *",
                        placeholder="e.g. AI"
                    )
                    weekday = st.selectbox("Weekday", DAYS)

                with c2:
                    start_date = st.date_input(
                        "Start Date",
                        value=date.today()
                    )
                    end_date = st.date_input(
                        "End Date",
                        value=date.today().replace(
                            year=date.today().year + 1
                        )
                    )
                    start_time = st.time_input(
                        "Start Time",
                        value=time(10, 0)
                    )
                    end_time = st.time_input(
                        "End Time",
                        value=time(12, 0)
                    )

                submitted = st.form_submit_button(
                    "Create Weekly Schedule",
                    type="primary",
                    use_container_width=True
                )

            if submitted:
                if not lecture_name.strip() or not course_name.strip():
                    st.warning("Lecture and course names are required.")
                elif end_date < start_date:
                    st.warning("End date must be after start date.")
                elif end_time <= start_time:
                    st.warning("End time must be after start time.")
                else:
                    payload = {
                        "lecture_name": lecture_name.strip(),
                        "course_name": course_name.strip(),
                        "weekday": DAYS.index(weekday),
                        "start_time": start_time.strftime("%H:%M:%S"),
                        "end_time": end_time.strftime("%H:%M:%S"),
                        "start_date": start_date.isoformat(),
                        "end_date": end_date.isoformat()
                    }

                    try:
                        result = api_post("/schedules", json=payload)
                        st.success("Weekly schedule created successfully.")
                        schedule = result.get("schedule", result)

                        if isinstance(schedule, dict):
                            st.write(
                                f"**Schedule ID:** {schedule.get('id', '-')}"
                            )
                            st.write(
                                f"**Generated Lectures:** "
                                f"{schedule.get('generated_count', '-')}"
                            )
                    except APIError as error:
                        st.error(f"Could not create schedule: {error}")

    with list_tab:
        if st.button("Refresh Schedules", key="refresh_schedules"):
            st.rerun()

        try:
            schedules = load_schedules()
            if not isinstance(schedules, list):
                schedules = []

            st.metric("Total Weekly Schedules", len(schedules))
            st.divider()

            if not schedules:
                st.info("No weekly schedules found.")
            else:
                for item in schedules:
                    schedule_id = item.get("id")

                    with st.expander(
                        f"{item.get('lecture_name', 'Schedule')} "
                        f"· #{schedule_id}"
                    ):
                        st.write(
                            f"**Course:** {item.get('course_name', '-')}"
                        )

                        day_index = item.get("weekday")
                        day_name = (
                            DAYS[day_index]
                            if isinstance(day_index, int)
                            and 0 <= day_index < 7
                            else str(day_index or "-")
                        )

                        c1, c2 = st.columns(2)
                        c1.write(f"**Weekday:** {day_name}")
                        c1.write(
                            f"**Start:** {format_time(item.get('start_time'))}"
                        )
                        c2.write(
                            f"**End:** {format_time(item.get('end_time'))}"
                        )
                        c2.write(
                            f"**Start Date:** "
                            f"{format_date(item.get('start_date'))}"
                        )
                        st.write(
                            f"**End Date:** "
                            f"{format_date(item.get('end_date'))}"
                        )

                        if st.button(
                            "View Schedule Details",
                            key=f"schedule_details_{schedule_id}"
                        ):
                            try:
                                details = api_get(
                                    f"/schedules/{schedule_id}"
                                )
                                st.json(details.get("schedule", details))
                            except APIError as error:
                                st.error(f"Could not load schedule: {error}")

        except APIError as error:
            st.error(f"Could not load schedules: {error}")


def render_lectures():
    render_header(
        title="Lectures Management",
        subtitle="Manage lectures, courses and recurring weekly schedules.",
        icon="calendar-week"
    )

    tabs = st.tabs([
        "All Lectures",
        "Weekly Schedules",
        "Create Lecture"
    ])

    with tabs[0]:
        render_all_lectures()

    with tabs[1]:
        render_weekly_schedules()

    with tabs[2]:
        render_create_lecture()
