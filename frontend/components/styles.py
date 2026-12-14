
import base64
from pathlib import Path
import streamlit as st


def load_styles():
    path = Path(__file__).resolve().parents[1] / "assets" / "Futuristic Face Recognition Interface.png"
    bg = (
        f'background:linear-gradient(rgba(5,12,28,.72),rgba(5,12,28,.82)),'
        f'url("data:image/png;base64,{base64.b64encode(path.read_bytes()).decode()}") center/cover fixed;'
        if path.exists() else
        "background:linear-gradient(135deg,#071326,#10264A,#09172D);"
    )

    st.markdown(f"""
    <style>
    /* Background */
    .stApp {{ {bg} color:#F1F5F9; }}
    [data-testid="stMain"] {{ background:transparent; }}
    .block-container {{ max-width:1450px; padding:2rem 1.5rem 3rem; }}

    /* Text */
    h1,h2,h3,h4,h5,h6 {{ color:#FFFFFF !important; }}
    [data-testid="stMain"] p,
    [data-testid="stMain"] label,
    [data-testid="stMain"] li,
    [data-testid="stMarkdownContainer"] *,
    [data-testid="stWidgetLabel"] *,
    [data-testid="stCaptionContainer"] * {{
        color:#F1F5F9 !important;
        opacity:1 !important;
    }}

    /* Sidebar */
    [data-testid="stSidebar"] {{
        background:#071326 !important;
        border-right:1px solid #385477;
    }}
    [data-testid="stSidebar"] * {{ color:#F1F5F9 !important; }}
    [data-testid="stHeader"] {{ background:#071326 !important; }}

    /* Alerts - single border */
    [data-testid="stAlert"] {{
        background:#102744 !important;
        background-color:#102744 !important;
        border:1px solid #398DEB !important;
        border-radius:10px !important;
        box-shadow:none !important;
        padding:12px 16px !important;
    }}
    [data-testid="stAlert"] > div,
    [data-testid="stAlert"] [data-testid="stMarkdownContainer"],
    [data-testid="stAlert"] [role="alert"] {{
        background:transparent !important;
        border:none !important;
        box-shadow:none !important;
    }}
    [data-testid="stAlert"] *,
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span {{
        color:#FFFFFF !important;
        -webkit-text-fill-color:#FFFFFF !important;
        opacity:1 !important;
    }}

    /* Cards and expanders */
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stMetric"],
    [data-testid="stExpander"] {{
        background:rgba(10,27,53,.97) !important;
        border:1px solid #385477 !important;
        border-radius:12px !important;
    }}
    [data-testid="stExpander"] summary * {{ color:#FFFFFF !important; }}
    [data-testid="stMetric"] * {{ color:#FFFFFF !important; }}
    [data-testid="stMetricValue"] {{ color:#67DDF2 !important; }}

    /* Selectbox */
    [data-baseweb="select"] > div {{
        background:#FFFFFF !important;
        border:1px solid #A8B8CC !important;
    }}
    [data-baseweb="select"] *,
    [data-baseweb="select"] input {{
        color:#101828 !important;
        -webkit-text-fill-color:#101828 !important;
        opacity:1 !important;
    }}
    [data-baseweb="popover"],
    [data-baseweb="menu"] {{ background:#FFFFFF !important; }}
    [data-baseweb="popover"] *,
    [data-baseweb="menu"] * {{
        color:#101828 !important;
        -webkit-text-fill-color:#101828 !important;
    }}

    /* Inputs */
    .stTextInput input,.stNumberInput input,
    .stDateInput input,.stTimeInput input,
    .stTextArea textarea {{
        background:#FFFFFF !important;
        color:#101828 !important;
        -webkit-text-fill-color:#101828 !important;
        border:1px solid #A8B8CC !important;
        border-radius:8px !important;
    }}
    input::placeholder,textarea::placeholder {{ color:#667085 !important; }}

    /* Buttons */
    .stButton button,.stDownloadButton button {{
        background:linear-gradient(135deg,#087EBA,#155EEF) !important;
        border:1px solid #398DEB !important;
        border-radius:9px !important;
    }}
    .stButton button *,
    .stDownloadButton button * {{
        color:#FFFFFF !important;
        -webkit-text-fill-color:#FFFFFF !important;
    }}

    /* Tabs and widgets */
    [data-testid="stTabs"] button {{ color:#FFFFFF !important; }}
    [data-testid="stTabs"] button[aria-selected="true"] {{ color:#67DDF2 !important; }}
    [data-testid="stRadio"] *,
    [data-testid="stCheckbox"] * {{ color:#F1F5F9 !important; }}
    [data-testid="stFileUploader"] {{
        background:rgba(13,32,60,.9) !important;
        border:1px dashed #398DEB !important;
    }}
    [data-testid="stFileUploader"] * {{ color:#F1F5F9 !important; }}

    /* Tables and progress */
    [data-testid="stDataFrame"],
    [data-testid="stTable"] {{ border:1px solid #385477 !important; }}
    [data-testid="stProgress"] > div > div {{ background:#22C5D9 !important; }}
    hr {{ border-color:#385477 !important; }}
    </style>
    """, unsafe_allow_html=True)
