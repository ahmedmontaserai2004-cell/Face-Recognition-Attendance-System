
import base64
from pathlib import Path
import streamlit as st


def load_styles():

    # =========================================
    # BACKGROUND IMAGE
    # =========================================

    path = (
        Path(__file__).resolve().parents[1]
        / "assets"
        / "Futuristic Face Recognition Interface.png"
    )

    if path.exists():
        image_data = base64.b64encode(
            path.read_bytes()
        ).decode("utf-8")

        bg = (
            "background:"
            "linear-gradient(rgba(5,12,28,.72),rgba(5,12,28,.82)),"
            f'url("data:image/png;base64,{image_data}") center/cover fixed;'
        )
    else:
        bg = (
            "background:linear-gradient("
            "135deg,#071326,#10264A,#09172D);"
        )

    # =========================================
    # GLOBAL CSS
    # =========================================

    st.markdown(
        f"""
        <style>

        /* =====================================
           1. BACKGROUND
        ===================================== */

        .stApp {{
            {bg}
            color: #F1F5F9;
        }}

        [data-testid="stMain"] {{
            background: transparent !important;
        }}

        [data-testid="stHeader"] {{
            background: rgba(7, 19, 38, 0.85) !important;
        }}

        .block-container {{
            max-width: 1450px;
            padding: 2rem 1.5rem 3rem;
        }}


        /* =====================================
           2. TEXT
        ===================================== */

        h1, h2, h3, h4, h5, h6 {{
            color: #FFFFFF !important;
        }}

        [data-testid="stMain"] p,
        [data-testid="stMain"] label,
        [data-testid="stMain"] li,
        [data-testid="stMarkdownContainer"] *,
        [data-testid="stWidgetLabel"] *,
        [data-testid="stCaptionContainer"] * {{
            color: #F1F5F9 !important;
            opacity: 1 !important;
        }}

        [data-testid="stCaptionContainer"] p {{
            color: #B8C7D9 !important;
        }}


        /* =====================================
           3. SIDEBAR
        ===================================== */

        [data-testid="stSidebar"] {{
            background: #071326 !important;
            border-right: 1px solid #385477;
        }}

        [data-testid="stSidebar"] * {{
            color: #F1F5F9 !important;
        }}

        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {{
            background: transparent !important;
        }}


        /* =====================================
           4. ALERTS
        ===================================== */

        [data-testid="stAlert"] {{
            background: #102744 !important;
            background-color: #102744 !important;
            border: 1px solid #398DEB !important;
            border-radius: 10px !important;
            box-shadow: none !important;
            padding: 12px 16px !important;
        }}

        [data-testid="stAlert"] > div,
        [data-testid="stAlert"] [data-testid="stMarkdownContainer"],
        [data-testid="stAlert"] [role="alert"] {{
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
        }}

        [data-testid="stAlert"] *,
        [data-testid="stAlert"] p,
        [data-testid="stAlert"] span {{
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            opacity: 1 !important;
        }}


        /* =====================================
           5. CARDS AND EXPANDERS
        ===================================== */

        [data-testid="stVerticalBlockBorderWrapper"],
        [data-testid="stMetric"],
        [data-testid="stExpander"] {{
            background: rgba(10, 27, 53, 0.97) !important;
            border: 1px solid #385477 !important;
            border-radius: 12px !important;
        }}

        [data-testid="stExpander"] summary * {{
            color: #FFFFFF !important;
        }}

        [data-testid="stMetric"] * {{
            color: #FFFFFF !important;
        }}

        [data-testid="stMetricValue"] {{
            color: #67DDF2 !important;
        }}

        [data-testid="stMetricLabel"] {{
            color: #B8C7D9 !important;
        }}


        /* =====================================
           6. SELECTBOX
        ===================================== */

        [data-baseweb="select"] > div {{
            background: #FFFFFF !important;
            border: 1px solid #A8B8CC !important;
            border-radius: 8px !important;
        }}

        [data-baseweb="select"] *,
        [data-baseweb="select"] input {{
            color: #101828 !important;
            -webkit-text-fill-color: #101828 !important;
            opacity: 1 !important;
        }}

        [data-baseweb="popover"],
        [data-baseweb="menu"] {{
            background: #FFFFFF !important;
        }}

        [data-baseweb="popover"] *,
        [data-baseweb="menu"] * {{
            color: #101828 !important;
            -webkit-text-fill-color: #101828 !important;
        }}


        /* =====================================
           7. INPUTS
        ===================================== */

        .stTextInput input,
        .stNumberInput input,
        .stDateInput input,
        .stTimeInput input,
        .stTextArea textarea {{
            background: #FFFFFF !important;
            color: #101828 !important;
            -webkit-text-fill-color: #101828 !important;
            border: 1px solid #A8B8CC !important;
            border-radius: 8px !important;
        }}

        input::placeholder,
        textarea::placeholder {{
            color: #667085 !important;
            -webkit-text-fill-color: #667085 !important;
        }}


        /* =====================================
           8. BUTTONS
        ===================================== */

        .stButton button,
        .stDownloadButton button,
        [data-testid="stFormSubmitButton"] button {{
            background: linear-gradient(
                135deg,
                #087EBA,
                #155EEF
            ) !important;

            border: 1px solid #398DEB !important;
            border-radius: 9px !important;
            color: #FFFFFF !important;
            transition: all 0.2s ease-in-out;
        }}

        .stButton button *,
        .stDownloadButton button *,
        [data-testid="stFormSubmitButton"] button * {{
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
        }}

        .stButton button:hover,
        .stDownloadButton button:hover,
        [data-testid="stFormSubmitButton"] button:hover {{
            background: linear-gradient(
                135deg,
                #119EDB,
                #3978FF
            ) !important;

            border-color: #67DDF2 !important;
            transform: translateY(-2px);
        }}


        /* =====================================
           9. FILE UPLOADER
        ===================================== */

        [data-testid="stFileUploader"] {{
            background: rgba(7, 19, 38, 0.88) !important;
            border: 1px solid #398DEB !important;
            border-radius: 14px !important;
            padding: 12px !important;
        }}

        /* Dropzone */
        [data-testid="stFileUploaderDropzone"] {{
            background: rgba(13, 32, 60, 0.96) !important;
            border: 1px dashed #398DEB !important;
            border-radius: 12px !important;
        }}

        /* Inner elements */
        [data-testid="stFileUploaderDropzone"] > div,
        [data-testid="stFileUploaderDropzone"] section {{
            background: transparent !important;
        }}

        /* Uploader text */
        [data-testid="stFileUploader"] p,
        [data-testid="stFileUploader"] span,
        [data-testid="stFileUploader"] small,
        [data-testid="stFileUploader"] label,
        [data-testid="stFileUploaderDropzoneInstructions"] {{
            color: #F1F5F9 !important;
            -webkit-text-fill-color: #F1F5F9 !important;
            opacity: 1 !important;
        }}

        /* Upload button */
        [data-testid="stFileUploaderDropzone"] button {{
            background: linear-gradient(
                135deg,
                #087EBA,
                #155EEF
            ) !important;

            border: 1px solid #398DEB !important;
            border-radius: 8px !important;
            color: #FFFFFF !important;
        }}

        [data-testid="stFileUploaderDropzone"] button *,
        [data-testid="stFileUploaderDropzone"] button span {{
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
        }}

        /* Upload icon */
        [data-testid="stFileUploader"] svg {{
            color: #67DDF2 !important;
        }}

        /* Hover */
        [data-testid="stFileUploaderDropzone"]:hover {{
            border-color: #67DDF2 !important;
            background: rgba(18, 43, 75, 0.98) !important;
        }}

        /* Uploaded file */
        [data-testid="stFileUploaderFile"] {{
            background: rgba(13, 32, 60, 0.96) !important;
            border: 1px solid #385477 !important;
            border-radius: 9px !important;
        }}

        [data-testid="stFileUploaderFile"] * {{
            color: #FFFFFF !important;
        }}


        /* =====================================
           10. TABS
        ===================================== */

        [data-testid="stTabs"] button {{
            color: #FFFFFF !important;
        }}

        [data-testid="stTabs"] button[aria-selected="true"] {{
            color: #67DDF2 !important;
            border-bottom-color: #67DDF2 !important;
        }}


        /* =====================================
           11. RADIO AND CHECKBOX
        ===================================== */

        [data-testid="stRadio"] *,
        [data-testid="stCheckbox"] * {{
            color: #F1F5F9 !important;
        }}


        /* =====================================
           12. TABLES
        ===================================== */

        [data-testid="stDataFrame"],
        [data-testid="stTable"] {{
            border: 1px solid #385477 !important;
            border-radius: 10px !important;
            overflow: hidden;
        }}


        /* =====================================
           13. PROGRESS
        ===================================== */

        [data-testid="stProgress"] > div > div {{
            background: #22C5D9 !important;
        }}


        /* =====================================
           14. DIVIDERS
        ===================================== */

        hr {{
            border-color: #385477 !important;
        }}


        /* =====================================
           15. RESPONSIVE
        ===================================== */

        @media (max-width: 768px) {{
            .block-container {{
                padding: 1rem !important;
            }}

            [data-testid="stMetric"] {{
                padding: 12px !important;
            }}
        }}

        </style>
        """,
        unsafe_allow_html=True
    )
