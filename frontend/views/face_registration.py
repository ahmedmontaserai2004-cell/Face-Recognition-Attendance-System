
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
            d = flash["details"]
            st.error("### Face Already Registered")
            st.write("This face is already registered to another student.")
            st.caption("Registration rejected. No new embeddings were saved.")

            c1, c2 = st.columns(2)
            c1.metric("Existing Student ID", d.get("existing_student_id", "-"))
            c2.metric("Embedding ID", d.get("existing_embedding_id", "-"))

            if d.get("similarity") is not None:
                st.metric("Similarity", f"{d['similarity'] * 100:.2f}%")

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

    for col, (angle, (title, description)) in zip(st.columns(3), CAMERAS.items()):
        with col:
            st.markdown(f"#### {title}")
            st.caption(description)
            captured = st.camera_input(
                f"Capture {title}",
                key=f"{prefix}_{angle}_{versions.get(angle, 0)}"
            )

            if captured:
                images[angle] = captured

            if angle in images:
                st.image(images[angle], caption=title, use_container_width=True)
                if st.button("Retake", key=f"{prefix}_retake_{angle}"):
                    images.pop(angle, None)
                    versions[angle] = versions.get(angle, 0) + 1
                    st.rerun()
            else:
                st.warning("Image not captured")


def render_progress(images):
    count = sum(a in images for a in CAMERAS)
    st.progress(count / 3)
    st.caption(f"Captured images: {count}/3")
    return count


def prepare_files(images):
    return [
        ("files", (f"{angle}.jpg", images[angle].getvalue(), "image/jpeg"))
        for angle in CAMERAS
    ]


def render_new_student_registration():
    data = st.session_state.registration_data or {}

    with st.form("student_registration_form"):
        code = st.text_input("Student Code *", data.get("student_code", ""))
        name = st.text_input("Full Name *", data.get("full_name", ""))
        email = st.text_input("Email", data.get("email", ""))

        departments = list(DEPARTMENTS)
        levels = list(LEVELS)

        department = st.selectbox(
            "Department", departments,
            index=next((i for i, x in enumerate(departments)
                        if DEPARTMENTS[x] == data.get("department", "CS")), 1)
        )
        level = st.selectbox(
            "Level", levels,
            index=next((i for i, x in enumerate(levels)
                        if LEVELS[x] == data.get("level", "1")), 0)
        )
        save = st.form_submit_button("Save Student Information", type="primary")

    if save:
        if not code.strip() or not name.strip():
            st.warning("Student Code and Full Name are required.")
        else:
            st.session_state.registration_data = {
                "student_code": code.strip(), "full_name": name.strip(),
                "email": email.strip(), "department": DEPARTMENTS[department],
                "level": LEVELS[level]
            }
            set_flash("success", "Student information saved.")
            st.rerun()

    data = st.session_state.registration_data
    if not data:
        st.info("Save student information before capturing face images.")
        return

    st.markdown("### Student Information")
    c1, c2 = st.columns(2)
    c1.write(f"**Name:** {data['full_name']}")
    c1.write(f"**Student Code:** {data['student_code']}")
    c2.write(f"**Department:** {data['department']}")
    c2.write(f"**Level:** {data['level']}")

    st.divider()
    st.markdown("### Capture Face Images")
    render_cameras("registration")
    images = st.session_state.registration_images
    count = render_progress(images)

    if st.button("Register Student", type="primary",
                 disabled=count != 3, use_container_width=True):
        try:
            with st.spinner("Registering student..."):
                result = api_post(
                    "/students/register-with-faces",
                    data=data.copy(), files=prepare_files(images)
                )

            student = result.get("student", {})
            set_flash(
                "success",
                f"Student registered successfully. ID: {student.get('id', '-')}"
            )
            st.session_state.registration_data = None
            clear_images("registration")
            st.rerun()

        except APIError as e:
            save_api_error(e)
            st.rerun()
        except Exception as e:
            set_flash("error", f"Unexpected error: {e}")
            st.rerun()

    if st.button("Cancel Registration"):
        st.session_state.registration_data = None
        clear_images("registration")
        st.rerun()


def render_add_faces_to_existing_student():
    try:
        students = api_get("/students").get("students", [])
    except APIError as e:
        st.error(f"Could not load students: {e}")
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
        "Choose Student", ids,
        format_func=lambda sid: (
            f"{lookup[sid]['student_code']} - {lookup[sid]['full_name']}"
        ),
        key="existing_student_selector"
    )

    if st.session_state.update_selected_student != selected_id:
        clear_images("update")
        st.session_state.update_selected_student = selected_id

    student = lookup[selected_id]
    st.markdown("### Student Information")
    c1, c2 = st.columns(2)
    c1.write(f"**Name:** {student.get('full_name', '-')}")
    c1.write(f"**Student Code:** {student.get('student_code', '-')}")
    c2.write(f"**Department:** {student.get('department', '-')}")
    c2.write(f"**Level:** {student.get('level', '-')}")

    if not student.get("is_active"):
        st.warning("This student is inactive.")
        return

    st.divider()
    st.markdown("### Capture Additional Face Images")
    render_cameras("update")
    images = st.session_state.update_images
    count = render_progress(images)

    if st.button("Add Faces to Student", type="primary",
                 disabled=count != 3, use_container_width=True):
        try:
            with st.spinner("Saving face images..."):
                result = api_post(
                    f"/students/{selected_id}/faces",
                    files=prepare_files(images)
                )

            set_flash(
                "success",
                f"Faces added successfully. New faces: "
                f"{result.get('registered_count', 0)}"
            )
            clear_images("update")
            st.rerun()

        except APIError as e:
            save_api_error(e)
            st.rerun()
        except Exception as e:
            set_flash("error", f"Unexpected error: {e}")
            st.rerun()


def render_face_registration():
    initialize_state()
    render_header(
        title="Face Registration",
        subtitle="Register new students or add face images to existing students.",
        icon="📸"
    )

    mode = st.radio(
        "Registration Mode", MODES, horizontal=True,
        key="face_registration_mode"
    )
    st.divider()

    if mode == MODES[0]:
        render_new_student_registration()
    else:
        render_add_faces_to_existing_student()

    st.divider()
    show_flash_message()
