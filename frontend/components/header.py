
import streamlit as st


def render_header(title, subtitle=None, icon="🎓"):

    html = f"""
    <div style="
        background: linear-gradient(135deg, #0F2344, #14325A);
        padding: 28px 32px;
        border-radius: 18px;
        border: 1px solid rgba(96, 165, 250, 0.30);
        margin-bottom: 25px;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.20);
    ">
        <div style="
            display: flex;
            align-items: center;
            gap: 20px;
        ">
            <div style="
                width: 65px;
                height: 65px;
                min-width: 65px;
                display: flex;
                align-items: center;
                justify-content: center;
                background: rgba(59, 130, 246, 0.18);
                border: 1px solid rgba(96, 165, 250, 0.30);
                border-radius: 16px;
                font-size: 34px;
            ">
                {icon}
            </div>

            <div>
                <h1 style="
                    margin: 0;
                    color: #FFFFFF;
                    font-size: 30px;
                    font-weight: 750;
                ">
                    {title}
                </h1>

                <p style="
                    margin: 8px 0 0 0;
                    color: #CBD5E1;
                    font-size: 15px;
                    line-height: 1.6;
                ">
                    {subtitle or ""}
                </p>
            </div>
        </div>
    </div>
    """

    st.html(html)
