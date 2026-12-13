
import streamlit as st

from frontend.components.header import render_header
from frontend.services.api_client import api_post, api_get, APIError


# =====================================================
# CONSTANTS
# =====================================================

DEPARTMENTS = {
    "Artificial Intelligence (AI)": "AI",
    "Computer Science (CS)": "CS",
    "Software Engineering (SW)": "SW",
    "Information Systems (IS)": "IS",
    "Information Technology (IT)": "IT",
}

LEVELS = {
    "Level 1": "1",
    "Level 2": "2",
    "Level 3": "3",
    "Level 4": "4",
}

CAMERAS = {
    "front": {
        "title": "Front Face",
        "description": "Look directly at the camera.",
    },
    "right": {
        "title": "Right Face",
        "description": "Turn your face slightly to the right.",
    },
    "left": {
        "title": "Left Face",
        "description": "Turn your face slightly to the left.",
    },
}

REGISTRATION_MODES = [
    "New Student Registration",
    "Add Faces to Existing Student",
]


# =====================================================
# SESSION STATE INITIALIZATION
# =====================================================

def initialize_registration_state():

    defaults = {
        "registration_data": None,
        "registration_images": {},
        "registration_camera_versions": {},

        "update_images": {},
        "update_camera_versions": {},
        "update_selected_student": None,

        "selected_face_student": None,

        "face_registration_mode": "New Student Registration",
    }

    for key, value in defaults.items():

        if key not in st.session_state:
            st.session_state[key] = value


# =====================================================
# CAMERA CAPTURE COMPONENT
# =====================================================

def render_face_cameras(
    images_key,
    versions_key,
    camera_prefix
):

    images = st.session_state[images_key]
    versions = st.session_state[versions_key]

    columns = st.columns(3)

    for column, (angle, camera_info) in zip(
        columns,
        CAMERAS.items()
    ):

        with column:

            st.markdown(f"#### {camera_info['title']}")

            st.caption(camera_info["description"])

            version = versions.get(angle, 0)

            camera_image = st.camera_input(
                f"Capture {camera_info['title']}",
                key=f"{camera_prefix}_{angle}_{version}"
            )

            if camera_image is not None:
                images[angle] = camera_image

            if angle in images:

                st.image(
                    images[angle],
                    caption=f"{camera_info['title']} Preview",
                    use_container_width=True
                )

                st.success("Image captured")

                if st.button(
                    f"Retake {camera_info['title']}",
                    key=f"{camera_prefix}_retake_{angle}",
                    use_container_width=True
                ):

                    images.pop(angle, None)

                    versions[angle] = version + 1

                    st.rerun()

            else:

                st.warning("Image not captured")


# =====================================================
# REGISTRATION PROGRESS
# =====================================================

def render_registration_progress(images):

    captured_count = sum(
        angle in images
        for angle in CAMERAS
    )

    st.progress(
        captured_count / len(CAMERAS)
    )

    st.write(
        f"Captured images: {captured_count}/3"
    )

    return captured_count


# =====================================================
# PREPARE MULTIPLE FILES
# =====================================================

def prepare_face_files(images):

    files = []

    for angle in CAMERAS:

        image = images[angle]

        files.append(
            (
                "files",
                (
                    f"{angle}.jpg",
                    image.getvalue(),
                    "image/jpeg"
                )
            )
        )

    return files


# =====================================================
# TAB 1: NEW STUDENT REGISTRATION
# =====================================================

def render_new_student_registration():

    st.markdown("### Student Information")

    registration_data = st.session_state["registration_data"]

    current_data = registration_data or {}

    with st.form("student_registration_form"):

        student_code = st.text_input(
            "Student Code *",
            value=current_data.get("student_code", ""),
            placeholder="Example: STU004"
        )

        full_name = st.text_input(
            "Full Name *",
            value=current_data.get("full_name", ""),
            placeholder="Enter student's full name"
        )

        email = st.text_input(
            "Email",
            value=current_data.get("email", ""),
            placeholder="student@example.com"
        )

        department_options = list(DEPARTMENTS.keys())

        current_department = current_data.get(
            "department",
            "CS"
        )

        department_index = next(
            (
                index
                for index, option in enumerate(department_options)
                if DEPARTMENTS[option] == current_department
            ),
            1
        )

        department = st.selectbox(
            "Department",
            options=department_options,
            index=department_index
        )

        level_options = list(LEVELS.keys())

        current_level = current_data.get("level", "1")

        level_index = next(
            (
                index
                for index, option in enumerate(level_options)
                if LEVELS[option] == current_level
            ),
            0
        )

        level = st.selectbox(
            "Level",
            options=level_options,
            index=level_index
        )

        save_information = st.form_submit_button(
            "Save / Update Student Information",
            type="primary"
        )

    if save_information:

        if not student_code.strip() or not full_name.strip():

            st.error(
                "Student Code and Full Name are required."
            )

        else:

            st.session_state["registration_data"] = {
                "student_code": student_code.strip(),
                "full_name": full_name.strip(),
                "email": email.strip(),
                "department": DEPARTMENTS[department],
                "level": LEVELS[level],
            }

            st.success(
                "Student information saved successfully."
            )

            st.rerun()

    registration_data = st.session_state["registration_data"]

    if not registration_data:

        st.info(
            "Save student information before capturing face images."
        )

        return

    st.divider()

    st.markdown("### Current Student Information")

    col1, col2 = st.columns(2)

    with col1:

        st.write(
            "**Student Code:**",
            registration_data["student_code"]
        )

        st.write(
            "**Full Name:**",
            registration_data["full_name"]
        )

        st.write(
            "**Email:**",
            registration_data["email"] or "-"
        )

    with col2:

        st.write(
            "**Department:**",
            registration_data["department"]
        )

        st.write(
            "**Level:**",
            registration_data["level"]
        )

    st.info(
        "You can update the information above before final registration."
    )

    st.divider()

    st.markdown("### Face Image Capture")

    st.write(
        "Capture three images of the same student from different angles."
    )

    render_face_cameras(
        images_key="registration_images",
        versions_key="registration_camera_versions",
        camera_prefix="new_student"
    )

    st.divider()

    st.markdown("### Registration Progress")

    images = st.session_state["registration_images"]

    captured_count = render_registration_progress(images)

    if captured_count != 3:

        st.warning(
            "Capture all three images before registering the student."
        )

    if st.button(
        "Register Student",
        type="primary",
        disabled=captured_count != 3,
        use_container_width=True
    ):

        files = prepare_face_files(images)

        form_data = registration_data.copy()

        try:

            with st.spinner(
                "Processing face images and registering student..."
            ):

                response = api_post(
                    "/students/register-with-faces",
                    data=form_data,
                    files=files
                )

            if response.get("status") == "created":

                student = response.get("student", {})

                st.success(
                    "Student registered successfully!"
                )

                st.write(
                    "**Student ID:**",
                    student.get("id", "-")
                )

                st.write(
                    "**Student Name:**",
                    student.get("full_name", "-")
                )

                st.write(
                    "**Registered Faces:**",
                    response.get("registered_faces_count", 0)
                )

                st.session_state["registration_data"] = None
                st.session_state["registration_images"] = {}
                st.session_state["registration_camera_versions"] = {}

                st.rerun()

            else:

                st.error(
                    f"Unexpected backend response: {response}"
                )

        except APIError as error:

            st.error(
                f"Registration failed: {error}"
            )

        except Exception as error:

            st.error(
                f"Unexpected error: {error}"
            )

    st.divider()

    if st.button(
        "Cancel New Registration",
        use_container_width=True
    ):

        st.session_state["registration_data"] = None
        st.session_state["registration_images"] = {}
        st.session_state["registration_camera_versions"] = {}

        st.rerun()


# =====================================================
# TAB 2: ADD FACES TO EXISTING STUDENT
# =====================================================

def render_add_faces_to_existing_student():

    st.markdown("### Select Existing Student")

    try:

        with st.spinner("Loading students..."):

            response = api_get("/students")

        students = response.get("students", [])

    except APIError as error:

        st.error(
            f"Could not load students: {error}"
        )

        return

    if not students:

        st.info(
            "No active students found. Register a student first."
        )

        return

    student_lookup = {
        student["id"]: student
        for student in students
    }

    student_ids = list(student_lookup.keys())

    # ==========================================
    # APPLY STUDENT SELECTED FROM STUDENTS PAGE
    # ==========================================

    requested_student_id = st.session_state.get(
        "selected_face_student"
    )

    if requested_student_id in student_ids:

        st.session_state["existing_student_selector"] = (
            requested_student_id
        )

    elif (
        "existing_student_selector" not in st.session_state
        or st.session_state["existing_student_selector"] not in student_ids
    ):

        st.session_state["existing_student_selector"] = student_ids[0]

    # Consume the requested selection after applying it.
    st.session_state["selected_face_student"] = None

    # ==========================================
    # STUDENT SELECTBOX
    # ==========================================

    selected_student_id = st.selectbox(
        "Choose Student",
        options=student_ids,
        format_func=lambda student_id: (
            f"{student_lookup[student_id]['student_code']} - "
            f"{student_lookup[student_id]['full_name']}"
        ),
        key="existing_student_selector"
    )

    # ==========================================
    # RESET IMAGES WHEN STUDENT CHANGES
    # ==========================================

    previous_student = st.session_state["update_selected_student"]

    if previous_student != selected_student_id:

        st.session_state["update_images"] = {}
        st.session_state["update_camera_versions"] = {}

        st.session_state["update_selected_student"] = (
            selected_student_id
        )

    student = student_lookup[selected_student_id]

    st.divider()

    st.markdown("### Student Information")

    col1, col2 = st.columns(2)

    with col1:

        st.write(
            "**Student Code:**",
            student.get("student_code", "-")
        )

        st.write(
            "**Full Name:**",
            student.get("full_name", "-")
        )

        st.write(
            "**Email:**",
            student.get("email") or "-"
        )

    with col2:

        st.write(
            "**Department:**",
            student.get("department") or "-"
        )

        st.write(
            "**Level:**",
            student.get("level") or "-"
        )

        st.write(
            "**Status:**",
            "Active" if student.get("is_active") else "Inactive"
        )

    if not student.get("is_active"):

        st.warning(
            "This student is inactive. Face registration is not allowed."
        )

        return

    st.divider()

    st.markdown("### Capture Additional Face Images")

    st.info(
        "Capture three new images of the selected student. "
        "These images will be added to the existing face embeddings."
    )

    render_face_cameras(
        images_key="update_images",
        versions_key="update_camera_versions",
        camera_prefix="existing_student"
    )

    st.divider()

    st.markdown("### Registration Progress")

    images = st.session_state["update_images"]

    captured_count = render_registration_progress(images)

    if captured_count != 3:

        st.warning(
            "Capture all three images before adding them to the student."
        )

    if st.button(
        "Add Faces to Student",
        type="primary",
        disabled=captured_count != 3,
        use_container_width=True
    ):

        files = prepare_face_files(images)

        try:

            with st.spinner(
                "Processing and saving additional face images..."
            ):

                response = api_post(
                    f"/students/{selected_student_id}/faces",
                    files=files
                )

            if response.get("status") == "registered":

                st.success(
                    "New face images added successfully!"
                )

                st.write(
                    "**Student:**",
                    student["full_name"]
                )

                st.write(
                    "**New Registered Faces:**",
                    response.get("registered_count", 0)
                )

                st.session_state["update_images"] = {}
                st.session_state["update_camera_versions"] = {}

                st.rerun()

            else:

                st.error(
                    f"Unexpected backend response: {response}"
                )

        except APIError as error:

            st.error(
                f"Face registration failed: {error}"
            )

        except Exception as error:

            st.error(
                f"Unexpected error: {error}"
            )


# =====================================================
# MAIN PAGE
# =====================================================

def render_face_registration():

    initialize_registration_state()

    render_header(
        title="Face Registration",
        subtitle="Register new students or add face images to existing students.",
        icon="📸"
    )

    # ==========================================
    # REGISTRATION MODE SELECTOR
    # ==========================================

    registration_mode = st.radio(
        "Choose Registration Mode",
        options=REGISTRATION_MODES,
        horizontal=True,
        key="face_registration_mode"
    )

    st.divider()

    # ==========================================
    # DISPLAY SELECTED MODE
    # ==========================================

    if registration_mode == "New Student Registration":

        render_new_student_registration()

    else:

        render_add_faces_to_existing_student()
