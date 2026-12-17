
import streamlit as st

from frontend.components.header import render_header
from frontend.services.api_client import api_get, api_post, APIError


DEPARTMENTS = {
    "Artificial Intelligence (AI)": "AI",
    "Computer Science (CS)": "CS",
    "Software Engineering (SW)": "SW",
    "Information Systems (IS)": "IS",
    "Information Technology (IT)": "IT",
}
LEVELS = {f"Level {i}": str(i) for i in range(1, 5)}
CAMERAS = {
    "front": ("Front Face", "Look directly at the camera."),
    "right": ("Right Face", "Turn slightly to the right."),
    "left": ("Left Face", "Turn slightly to the left."),
}
MODES = ["New Student Registration", "Add Faces to Existing Student"]


def initialize_state():
    defaults = {
        "registration_data": None,
        "registration_images": {},
        "registration_camera_versions": {},
        "update_images": {},
        "update_camera_versions": {},
        "update_selected_student": None,
        "selected_face_student": None,
        "face_registration_mode": MODES[0],
        "face_registration_flash": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def set_flash(kind, message="", details=None):
    st.session_state.face_registration_flash = {
        "kind": kind, "message": message, "details": details or {}
    }


def save_api_error(error):
    if error.status_code == 409 and isinstance(error.detail, dict):
        set_flash("duplicate", details=error.detail)
    else:
        set_flash("error", str(error))


def show_flash_message():
    flash = st.session_state.face_registration_flash
    if not flash:
        return

    with st.container(border=True):
        if flash["kind"] == "duplicate":
            details = flash["details"]
            st.error("Face Already Registered")
            st.write("This face is already registered to another student.")
            st.caption("No new face embeddings were saved.")

            c1, c2 = st.columns(2)
            c1.metric("Existing Student ID",
                      details.get("existing_student_id", "-"))
            c2.metric("Embedding ID",
                      details.get("existing_embedding_id", "-"))

            if details.get("similarity") is not None:
                st.metric(
                    "Similarity",
                    f"{details['similarity'] * 100:.2f}%"
                )

        elif flash["kind"] == "success":
            st.success(flash["message"])
        else:
            st.error(flash["message"])

        if st.button("Dismiss Message", key="dismiss_face_message"):
            st.session_state.face_registration_flash = None
            st.rerun()


def clear_images(prefix):
    st.session_state[f"{prefix}_images"] = {}
    st.session_state[f"{prefix}_camera_versions"] = {}


def render_cameras(prefix):
    images = st.session_state[f"{prefix}_images"]
    versions = st.session_state[f"{prefix}_camera_versions"]

    for col, (angle, (title, description)) in zip(
        st.columns(3), CAMERAS.items()
    ):
        with col:
            with st.container(border=True):
                st.markdown(f"#### {title}")
                st.caption(description)

                captured = st.camera_input(
                    f"Capture {title}",
                    key=f"{prefix}_{angle}_{versions.get(angle, 0)}"
                )

                if captured:
                    images[angle] = captured

                if angle in images:
                    st.image(
                        images[angle],
                        caption=f"{title} - Captured",
                        use_container_width=True
                    )
                    st.success("Image captured")

                    if st.button(
                        "Retake Photo",
                        key=f"{prefix}_retake_{angle}",
                        use_container_width=True
                    ):
                        images.pop(angle, None)
                        versions[angle] = versions.get(angle, 0) + 1
                        st.rerun()
                else:
                    st.info("Waiting for capture")


def render_progress(images):
    count = sum(angle in images for angle in CAMERAS)
    st.markdown("#### Capture Progress")
    st.progress(count / 3)
    st.caption(f"{count} of 3 face images captured")
    return count


def prepare_files(images):
    return [
        ("files", (f"{angle}.jpg", images[angle].getvalue(), "image/jpeg"))
        for angle in CAMERAS
    ]


def render_student_summary(data):
    with st.container(border=True):
        st.markdown("#### Student Information")
        c1, c2 = st.columns(2)

        c1.write(f"**Name:** {data.get('full_name', '-')}")
        c1.write(f"**Student Code:** {data.get('student_code', '-')}")
        c2.write(f"**Department:** {data.get('department', '-')}")
        c2.write(f"**Level:** {data.get('level', '-')}")


def render_new_student_registration():
    data = st.session_state.registration_data or {}

    st.markdown("### 01 · Student Details")
    st.caption("Enter the student's academic information.")

    with st.form("student_registration_form"):
        c1, c2 = st.columns(2)

        with c1:
            code = st.text_input(
                "Student Code *",
                value=data.get("student_code", ""),
                placeholder="e.g. 2026001"
            )
            name = st.text_input(
                "Full Name *",
                value=data.get("full_name", ""),
                placeholder="Student full name"
            )

        with c2:
            email = st.text_input(
                "Email",
                value=data.get("email", ""),
                placeholder="student@example.com"
            )

            departments = list(DEPARTMENTS)
            levels = list(LEVELS)

            department = st.selectbox(
                "Department",
                departments,
                index=next(
                    (i for i, x in enumerate(departments)
                     if DEPARTMENTS[x] == data.get("department", "CS")),
                    1
                )
            )

            level = st.selectbox(
                "Academic Level",
                levels,
                index=next(
                    (i for i, x in enumerate(levels)
                     if LEVELS[x] == data.get("level", "1")),
                    0
                )
            )

        save = st.form_submit_button(
            "Save Student Information",
            type="primary",
            use_container_width=True
        )

    if save:
        if not code.strip() or not name.strip():
            st.warning("Student Code and Full Name are required.")
        else:
            st.session_state.registration_data = {
                "student_code": code.strip(),
                "full_name": name.strip(),
                "email": email.strip(),
                "department": DEPARTMENTS[department],
                "level": LEVELS[level],
            }
            set_flash("success", "Student information saved.")
            st.rerun()

    data = st.session_state.registration_data

    if not data:
        st.info("Save student information before capturing face images.")
        return

    render_student_summary(data)

    st.divider()
    st.markdown("### 02 · Face Capture")
    st.caption(
        "Capture three clear images. Keep good lighting and make sure "
        "the face is visible."
    )

    render_cameras("registration")
    count = render_progress(st.session_state.registration_images)

    st.button(
        "Register Student",
        type="primary",
        disabled=count != 3,
        use_container_width=True,
        key="register_student_button",
        on_click=register_new_student
    )

    if st.button("Cancel Registration", use_container_width=True):
        st.session_state.registration_data = None
        clear_images("registration")
        st.rerun()


def register_new_student():
    data = st.session_state.registration_data
    images = st.session_state.registration_images

    if not data or len(images) != 3:
        set_flash("error", "Complete student information and capture all images.")
        return

    try:
        with st.spinner("Registering student and processing face images..."):
            result = api_post(
                "/students/register-with-faces",
                data=data.copy(),
                files=prepare_files(images)
            )

        student = result.get("student", {})
        set_flash(
            "success",
            f"Student registered successfully. ID: {student.get('id', '-')}"
        )
        st.session_state.registration_data = None
        clear_images("registration")

    except APIError as error:
        save_api_error(error)
    except Exception as error:
        set_flash("error", f"Unexpected error: {error}")


def render_add_faces_to_existing_student():
    st.markdown("### 01 · Select Student")
    st.caption("Choose an active student to add more face images.")

    try:
        students = api_get("/students").get("students", [])
    except APIError as error:
        st.error(f"Could not load students: {error}")
        return

    if not students:
        st.info("No students found. Register a student first.")
        return

    lookup = {s["id"]: s for s in students}
    ids = list(lookup)
    requested = st.session_state.selected_face_student

    if requested in ids:
        st.session_state.existing_student_selector = requested
    elif st.session_state.get("existing_student_selector") not in ids:
        st.session_state.existing_student_selector = ids[0]

    st.session_state.selected_face_student = None

    selected_id = st.selectbox(
        "Choose Student",
        ids,
        format_func=lambda sid: (
            f"{lookup[sid].get('student_code', '-')} - "
            f"{lookup[sid].get('full_name', '-')}"
        ),
        key="existing_student_selector"
    )

    if st.session_state.update_selected_student != selected_id:
        clear_images("update")
        st.session_state.update_selected_student = selected_id

    student = lookup[selected_id]
    render_student_summary(student)

    if not student.get("is_active"):
        st.warning("This student is inactive. Activate the student first.")
        return

    st.divider()
    st.markdown("### 02 · Additional Face Capture")
    st.caption("Capture three additional face angles.")

    render_cameras("update")
    count = render_progress(st.session_state.update_images)

    st.button(
        "Add Faces to Student",
        type="primary",
        disabled=count != 3,
        use_container_width=True,
        key="add_student_faces_button",
        on_click=add_faces_to_student,
        args=(selected_id,)
    )


def add_faces_to_student(student_id):
    images = st.session_state.update_images

    if len(images) != 3:
        set_flash("error", "Capture all three images first.")
        return

    try:
        with st.spinner("Saving additional face images..."):
            result = api_post(
                f"/students/{student_id}/faces",
                files=prepare_files(images)
            )

        set_flash(
            "success",
            f"Faces added successfully. New faces: "
            f"{result.get('registered_count', 0)}"
        )
        clear_images("update")

    except APIError as error:
        save_api_error(error)
    except Exception as error:
        set_flash("error", f"Unexpected error: {error}")


def render_face_registration():
    initialize_state()

    st.markdown("""
    <style>
    [data-testid="stForm"] {
        background: #10243A;
        border: 1px solid #294765;
        border-radius: 14px;
        padding: 20px;
    }
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: #294765;
    }
    div[data-testid="stProgressBar"] > div > div {
        background-color: #32C8E5;
    }
    </style>
    """, unsafe_allow_html=True)

    # render_header(
    #     title="Face Registration",
    #     subtitle="Secure student identity registration and face management.",
    #     icon="📸"
    # )
    render_header(
    title="Face Registration",
    subtitle="Secure student identity registration and face management.",
    icon="◉"
)

    st.markdown("### Registration Workspace")

    mode = st.radio(
        "Registration Mode",
        MODES,
        horizontal=True,
        key="face_registration_mode"
    )

    st.divider()

    if mode == MODES[0]:
        render_new_student_registration()
    else:
        render_add_faces_to_existing_student()

    st.divider()
    show_flash_message()
