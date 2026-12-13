
import base64
from pathlib import Path
import streamlit as st


def load_styles():

    # =====================================
    # BACKGROUND
    # =====================================

    image_path = (
        Path(__file__).resolve().parents[1]
        / "assets"
        / "ai_background.png"
    )

    if image_path.exists():

        encoded_image = base64.b64encode(
            image_path.read_bytes()
        ).decode("utf-8")

        background = f"""
            background-image:
                linear-gradient(
                    rgba(5, 12, 28, 0.88),
                    rgba(5, 12, 28, 0.92)
                ),
                url("data:image/png;base64,{encoded_image}");

            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        """

    else:

        background = """
            background: linear-gradient(
                135deg,
                #071326,
                #10264A,
                #0B1930
            );
        """

    # =====================================
    # GLOBAL THEME
    # =====================================

    st.markdown(
        f"""
        <style>

        /* MAIN APPLICATION */

        .stApp {{
            {background}
            color: #F1F5F9 !important;
        }}

        [data-testid="stMain"] {{
            background: transparent !important;
        }}

        .block-container {{
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1450px;
        }}


        /* GLOBAL TEXT */

        [data-testid="stMain"] {{
            color: #E2E8F0 !important;
        }}

        [data-testid="stMain"] p,
        [data-testid="stMain"] label,
        [data-testid="stMain"] li,
        [data-testid="stMain"] small,
        [data-testid="stMain"] .stCaption,
        [data-testid="stMain"] [data-testid="stWidgetLabel"],
        [data-testid="stMain"] [data-testid="stWidgetLabel"] *,
        [data-testid="stMain"] [data-testid="stMarkdownContainer"] p {{
            color: #E2E8F0 !important;
        }}

        [data-testid="stMain"] h1,
        [data-testid="stMain"] h2,
        [data-testid="stMain"] h3,
        [data-testid="stMain"] h4,
        [data-testid="stMain"] h5,
        [data-testid="stMain"] h6 {{
            color: #FFFFFF !important;
            font-weight: 700 !important;
        }}


        /* SIDEBAR */

        [data-testid="stSidebar"] {{
            background: rgba(5, 14, 34, 0.98) !important;
            border-right: 1px solid rgba(96, 165, 250, 0.25);
        }}

        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] a {{
            color: #E2E8F0 !important;
        }}


        /* BUTTONS */

        .stButton > button,
        .stDownloadButton > button {{
            background: linear-gradient(
                135deg,
                #2563EB,
                #1D4ED8
            ) !important;

            color: #FFFFFF !important;
            border: 1px solid rgba(96, 165, 250, 0.3) !important;
            border-radius: 9px !important;
            font-weight: 600 !important;
            transition: 0.2s ease;
        }}

        .stButton > button *,
        .stDownloadButton > button * {{
            color: #FFFFFF !important;
        }}

        .stButton > button:hover,
        .stDownloadButton > button:hover {{
            background: #1E40AF !important;
            border-color: #60A5FA !important;
        }}


        /* INPUTS */

        .stTextInput input,
        .stNumberInput input,
        .stDateInput input,
        .stTimeInput input,
        .stTextArea textarea {{
            background: #F8FAFC !important;
            color: #111827 !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 9px !important;
        }}

        .stTextInput input::placeholder,
        .stTextArea textarea::placeholder {{
            color: #64748B !important;
        }}


        /* SELECTBOX */

        [data-baseweb="select"] > div {{
            background: #F8FAFC !important;
            color: #111827 !important;
        }}

        [data-baseweb="select"] * {{
            color: #111827 !important;
        }}

        [data-baseweb="popover"],
        [data-baseweb="menu"] {{
            background: #FFFFFF !important;
        }}

        [data-baseweb="popover"] *,
        [data-baseweb="menu"] * {{
            color: #111827 !important;
        }}


        /* TABS - ALL PAGES */

        [data-testid="stTabs"] button[role="tab"],
        [data-testid="stTabs"] button[data-baseweb="tab"] {{
            color: #CBD5E1 !important;
            opacity: 1 !important;
            font-weight: 600 !important;
        }}

        [data-testid="stTabs"] button[role="tab"] *,
        [data-testid="stTabs"] button[data-baseweb="tab"] * {{
            color: #CBD5E1 !important;
            opacity: 1 !important;
        }}

        [data-testid="stTabs"] button[aria-selected="true"],
        [data-testid="stTabs"] button[aria-selected="true"] * {{
            color: #FFFFFF !important;
            font-weight: 700 !important;
        }}

        [data-testid="stTabs"] button[role="tab"]:hover,
        [data-testid="stTabs"] button[role="tab"]:hover * {{
            color: #60A5FA !important;
        }}


        /* METRICS */

        [data-testid="stMetric"] {{
            background: rgba(10, 25, 50, 0.94) !important;
            border: 1px solid rgba(96, 165, 250, 0.25);
            border-radius: 14px;
            padding: 18px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.12);
        }}

        [data-testid="stMetric"] * {{
            color: #FFFFFF !important;
        }}


        /* DATAFRAME */

        [data-testid="stDataFrame"],
        [data-testid="stTable"] {{
            border: 1px solid rgba(148, 163, 184, 0.3);
            border-radius: 10px;
            overflow: hidden;
        }}


        /* EXPANDERS */

        [data-testid="stExpander"] {{
            background: rgba(15, 35, 68, 0.75) !important;
            border: 1px solid rgba(148, 163, 184, 0.3);
            border-radius: 10px;
        }}

        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary * {{
            color: #F1F5F9 !important;
        }}


        /* CHECKBOX & RADIO */

        [data-testid="stCheckbox"] label,
        [data-testid="stCheckbox"] label *,
        [data-testid="stRadio"] label,
        [data-testid="stRadio"] label * {{
            color: #E2E8F0 !important;
        }}


        /* ALERTS */

        [data-testid="stAlert"] {{
            border-radius: 10px;
        }}


        /* FILE UPLOADER */

        [data-testid="stFileUploader"] {{
            background: rgba(15, 35, 68, 0.65);
            border: 1px dashed rgba(96, 165, 250, 0.4);
            border-radius: 12px;
            padding: 10px;
        }}

        [data-testid="stFileUploader"] * {{
            color: #E2E8F0 !important;
        }}


        /* PROGRESS */

        [data-testid="stProgress"] {{
            background: rgba(148, 163, 184, 0.2);
            border-radius: 10px;
        }}


        /* DIVIDERS */

        hr {{
            border-color: rgba(148, 163, 184, 0.3);
        }}

        </style>
        """,
        unsafe_allow_html=True
    )
