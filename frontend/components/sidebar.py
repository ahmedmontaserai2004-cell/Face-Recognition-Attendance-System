

import streamlit as st


def render_sidebar():

    with st.sidebar:

        st.markdown(
            """
            <div style="padding: 15px 5px 25px 5px;">
                <h2 style="color: #FFFFFF; margin-bottom: 0;">
                    🎓 Smart Attendance
                </h2>
                <p style="color: #94A3B8; font-size: 13px;">
                    Face Recognition System
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("---")

        pages = {
            "Dashboard": "📊",
            "Students": "👨‍🎓",
            "Face Registration": "📸",
            "Lectures": "📚",
            "Enrollment": "📝",
            "Database Management": "🗄️",
            "Live Attendance": "📷",
            "Reports": "📈",
        }

        # ======================================
        # HANDLE PAGE NAVIGATION BEFORE RADIO
        # ======================================

        if st.session_state.pop(
            "navigate_to_face_registration",
            False
        ):

            st.session_state["main_navigation"] = "Face Registration"

        # ======================================
        # MAIN NAVIGATION
        # ======================================

        selected_page = st.radio(
            "MAIN MENU",
            options=list(pages.keys()),
            format_func=lambda page: f"{pages[page]}  {page}",
            label_visibility="collapsed",
            key="main_navigation"
        )

        st.markdown("---")

        # ======================================
        # FOOTER
        # ======================================

        st.markdown(
            """
            <div style="padding: 10px 5px; color: #94A3B8;
                        font-size: 12px;">
                <p>Smart Attendance System</p>
                <p>Version 1.0.0</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        return selected_page
