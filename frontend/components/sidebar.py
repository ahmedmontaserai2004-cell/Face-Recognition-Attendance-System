
# import streamlit as st
# from streamlit_option_menu import option_menu


# def render_sidebar():

#     pages = [
#            "Dashboard",
#            "Students",
#            "Face Registration",
#            "Lectures",
#            "Enrollment",
#            "Database Management",
#            "Live Attendance",
#            "Reports",
#            "SVM Model Testing",
#          ]

#     icons = [
#     "speedometer2",
#     "people",
#     "person-bounding-box",
#     "journal-bookmark",
#     "person-plus",
#     "database",
#     "camera-video",
#     "graph-up-arrow",
#     "cpu",
#     ]
#     if st.session_state.pop("navigate_to_face_registration", False):
#         st.session_state["main_navigation"] = "Face Registration"

#     current = st.session_state.get("main_navigation", "Dashboard")
#     index = pages.index(current) if current in pages else 0

#     st.markdown("""
#     <style>
#     [data-testid="stSidebar"] {
#         background: linear-gradient(180deg,#061326,#0B1D36);
#         border-right: 1px solid #244666;
#     }
#     [data-testid="stSidebar"] > div:first-child {
#         padding: 22px 14px;
#     }
#     .sidebar-brand {
#         background: linear-gradient(145deg,#102B4B,#0A1B32);
#         border: 1px solid #285477;
#         border-radius: 16px;
#         padding: 22px 10px;
#         text-align: center;
#         margin-bottom: 28px;
#     }
#     .sidebar-brand .logo {color:#55DDF2;font-size:34px;}
#     .sidebar-brand h2 {color:#F8FAFC;font-size:19px;margin:5px 0;}
#     .sidebar-brand p {color:#67DDF2;font-size:10px;letter-spacing:1.5px;}
#     .sidebar-section {
#         color:#7899B8;font-size:10px;font-weight:700;
#         letter-spacing:2px;margin-bottom:12px;
#     }
#     .sidebar-footer {
#         border-top:1px solid #263F5B;margin-top:28px;
#         padding-top:16px;text-align:center;
#         color:#8297AE;font-size:11px;line-height:1.9;
#     }
#     </style>
#     """, unsafe_allow_html=True)

#     with st.sidebar:
#         st.markdown("""
#         <div class="sidebar-brand">
#             <div class="logo">◈</div>
#             <h2>Smart Attendance</h2>
#             <p>FACE RECOGNITION SYSTEM</p>
#         </div>
#         <div class="sidebar-section">MAIN MENU</div>
#         """, unsafe_allow_html=True)

#         selected = option_menu(
#             None, pages, icons=icons,
#             default_index=index,
#             key="main_navigation",
#             styles={
#                 "container": {
#                     "padding": "10px",
#                     "background-color": "#0B1D36",
#                     "border": "1px solid #203E5D",
#                     "border-radius": "14px",
#                 },
#                 "icon": {"color": "#58D8ED", "font-size": "18px"},
#                 "nav-link": {
#                     "font-size": "13px",
#                     "color": "#DCE8F5",
#                     "padding": "11px 13px",
#                     "margin": "4px 0",
#                     "border-radius": "9px",
#                     "background-color": "#122A45",
#                     "--hover-color": "#1A3B5D",
#                 },
#                 "nav-link-selected": {
#                     "background-color": "#075985",
#                     "color": "#FFFFFF",
#                     "font-weight": "700",
#                     "border": "1px solid #28BFD5",
#                 },
#             },
#         )

#         st.markdown("""
#         <div class="sidebar-footer">
#             <b style="color:#67DDF2;">SMART ATTENDANCE SYSTEM</b><br>
#             AI Powered • Version 1.0.0<br>
#             © 2026 All Rights Reserved
#         </div>
#         """, unsafe_allow_html=True)

#     return selected




import streamlit as st
from streamlit_option_menu import option_menu


def render_sidebar():
    pages = [
        "Dashboard", "Students", "Face Registration",
        "Lectures", "Enrollment", "Database Management",
        "Live Attendance", "Reports", "SVM Model Testing"
    ]

    icons = [
        "house", "people", "person-bounding-box",
        "calendar-week", "person-plus", "database",
        "camera-video", "bar-chart", "cpu"
    ]

    if st.session_state.pop("navigate_to_face_registration", False):
        st.session_state["main_navigation"] = "Face Registration"

    current = st.session_state.get("main_navigation", "Dashboard")
    index = pages.index(current) if current in pages else 0

    with st.sidebar:
        st.markdown("""
        <style>
        [data-testid="stSidebar"],
        [data-testid="stSidebar"] > div,
        [data-testid="stSidebar"] section {
            background-color: #071426 !important;
        }

        [data-testid="stSidebar"] {
            border-right: 1px solid #193A55;
        }

        [data-testid="stSidebar"] * {
            color: #DCE8F3;
        }

        [data-testid="stSidebar"] .nav-link {
            background-color: transparent !important;
            color: #C5D4E3 !important;
            border-radius: 8px !important;
            margin: 4px 0 !important;
        }

        [data-testid="stSidebar"] .nav-link:hover {
            background-color: #142F49 !important;
            color: #55DDF2 !important;
        }

        [data-testid="stSidebar"] .nav-link-selected {
            background-color: #123B56 !important;
            color: #55DDF2 !important;
            border-left: 4px solid #55DDF2 !important;
        }

        [data-testid="stSidebar"] .nav-link i {
            color: #55DDF2 !important;
        }
        </style>

        <div style="padding:22px 10px 25px;">
            <div style="font-size:12px;color:#55DDF2;
                        font-weight:bold;letter-spacing:2px;">
                FACE RECOGNITION
            </div>
            <div style="font-size:23px;color:#FFFFFF;
                        font-weight:800;margin-top:8px;">
                Attendance System
            </div>
            <div style="font-size:11px;color:#829BB3;
                        margin-top:6px;">
                Management Dashboard
            </div>
        </div>
        <hr style="border-color:#193A55;">
        """, unsafe_allow_html=True)

        selected = option_menu(
            menu_title=None,
            options=pages,
            icons=icons,
            default_index=index,
            key="main_navigation",
            styles={
                "container": {
                    "padding": "5px",
                    "background-color": "#071426"
                },
                "icon": {
                    "color": "#55DDF2",
                    "font-size": "17px"
                },
                "nav-link": {
                    "font-size": "14px",
                    "text-align": "left",
                    "padding": "12px",
                    "margin": "4px 0",
                    "color": "#C5D4E3",
                    "background-color": "#071426"
                },
                "nav-link-selected": {
                    "background-color": "#123B56",
                    "color": "#55DDF2",
                    "font-weight": "bold"
                }
            }
        )

        st.markdown("""
        <div style="margin-top:30px;padding:15px 10px;
                    border-top:1px solid #193A55;">
            <div style="color:#55DDF2;font-size:11px;
                        font-weight:bold;">
                SYSTEM STATUS
            </div>
            <div style="color:#829BB3;font-size:10px;
                        margin-top:6px;">
                Smart Attendance Platform
            </div>
        </div>
        """, unsafe_allow_html=True)

    return selected




