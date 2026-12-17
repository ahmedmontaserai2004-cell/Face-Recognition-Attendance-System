
import streamlit as st
from PIL import Image, ImageDraw
from io import BytesIO
from html import escape


# =====================================================
# ICON COLORS
# =====================================================

CYAN = "#67DDF2"
ICON_BG = "#173B59"
BORDER = "#39718E"


# =====================================================
# DRAW ICONS AS PNG
# =====================================================

def create_icon(name):

    img = Image.new("RGBA", (128, 128), ICON_BG)
    draw = ImageDraw.Draw(img)

    def line(points, width=6):
        draw.line(points, fill=CYAN, width=width, joint="curve")

    def rect(box, radius=8, width=5):
        draw.rounded_rectangle(
            box, radius=radius, outline=CYAN, width=width
        )

    def circle(box, width=5):
        draw.ellipse(box, outline=CYAN, width=width)

    if name == "dashboard":
        rect((15, 15, 55, 65))
        rect((72, 15, 113, 43))
        rect((72, 58, 113, 113))
        rect((15, 80, 55, 113))

    elif name == "students":
        circle((43, 17, 83, 57))
        circle((10, 32, 42, 64))
        circle((86, 32, 118, 64))
        line([(18, 108), (18, 91), (27, 76), (43, 69)])
        line([(110, 108), (110, 91), (101, 76), (85, 69)])
        line([(34, 112), (34, 91), (48, 75), (78, 75), (94, 91), (94, 112)])

    elif name == "face registration":
        line([(15, 38), (15, 15), (38, 15)])
        line([(90, 15), (113, 15), (113, 38)])
        line([(15, 90), (15, 113), (38, 113)])
        line([(90, 113), (113, 113), (113, 90)])
        circle((43, 28, 85, 70))
        line([(42, 88), (55, 79), (73, 79), (86, 88)])

    elif name == "lectures":
        rect((14, 25, 114, 110), radius=10)
        line([(14, 48), (114, 48)])
        line([(39, 14), (39, 35)])
        line([(89, 14), (89, 35)])
        for x in (36, 64, 92):
            for y in (68, 91):
                circle((x-4, y-4, x+4, y+4), width=4)

    elif name == "enrollment":
        circle((22, 20, 68, 66))
        line([(12, 111), (12, 96), (28, 78), (59, 78), (72, 91)])
        line([(91, 43), (91, 91)])
        line([(67, 67), (115, 67)])

    elif name == "database":
        draw.ellipse((17, 15, 111, 48), outline=CYAN, width=6)
        line([(17, 31), (17, 96)])
        line([(111, 31), (111, 96)])
        draw.arc((17, 78, 111, 111), 0, 180, fill=CYAN, width=6)
        draw.arc((17, 44, 111, 76), 0, 180, fill=CYAN, width=5)

    elif name == "live attendance":
        rect((10, 28, 87, 100))
        line([(87, 48), (116, 30), (116, 98), (87, 80)])
        circle((34, 43, 63, 72), width=4)

    elif name == "reports":
        line([(15, 15), (15, 111), (114, 111)])
        line([(29, 88), (49, 65), (69, 80), (104, 32)])
        line([(83, 32), (104, 32), (104, 53)])

    elif name == "svm model testing":
        rect((28, 28, 100, 100))
        rect((46, 46, 82, 82))
        for x in (42, 86):
            line([(x, 10), (x, 28)])
            line([(x, 100), (x, 118)])
        for y in (42, 86):
            line([(10, y), (28, y)])
            line([(100, y), (118, y)])

    draw.rounded_rectangle(
        (1, 1, 126, 126),
        radius=20,
        outline=BORDER,
        width=2
    )

    output = BytesIO()
    img.save(output, format="PNG")
    output.seek(0)

    return output


# =====================================================
# PAGE ICON MAPPING
# =====================================================

PAGE_ICONS = {
    "dashboard": "dashboard",
    "students": "students",
    "face registration": "face registration",
    "lectures": "lectures",
    "enrollment": "enrollment",
    "database management": "database",
    "live attendance": "live attendance",
    "reports": "reports",
    "svm model testing": "svm model testing",
}


# =====================================================
# HEADER COMPONENT
# =====================================================

def render_header(title, subtitle=None, icon=None):

    page_key = str(title).strip().lower()
    icon_name = PAGE_ICONS.get(page_key, "dashboard")

    safe_title = escape(str(title))
    safe_subtitle = escape(str(subtitle or ""))

    left, right = st.columns(
        [1, 8],
        vertical_alignment="center"
    )

    with left:
        st.image(
            create_icon(icon_name),
            width=68
        )

    with right:
        st.html(f"""
            <div style="
                padding:8px 0;
                min-width:0;
            ">
                <h1 style="
                    color:#FFFFFF;
                    font-size:28px;
                    font-weight:750;
                    margin:0 0 6px 0;
                    padding:0;
                    line-height:1.3;
                ">{safe_title}</h1>

                <p style="
                    color:#B8CADD;
                    font-size:14px;
                    margin:0;
                    padding:0;
                    line-height:1.6;
                ">{safe_subtitle}</p>
            </div>
        """)

    st.html("""
        <div style="
            border-top:1px solid #294968;
            margin:12px 0 25px 0;
        "></div>
    """)

