import streamlit as st
from rembg import remove
from PIL import Image, ImageColor
from io import BytesIO

st.set_page_config(page_title="AI Background Remover", page_icon="🖼️", layout="wide")

st.markdown(
    """
    <style>
    :root {
        --bg: #07111f;
        --panel: rgba(15, 23, 42, 0.9);
        --accent: #4f46e5;
        --accent-2: #06b6d4;
        --text: #f8fafc;
        --muted: #94a3b8;
        --border: rgba(255,255,255,0.12);
    }
    html, body {
        height: auto;
        overflow: auto;
    }
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #020617 0%, #0f172a 45%, #111827 100%);
        color: var(--text);
        min-height: 100vh;
        overflow: visible;
    }
    .block-container {
        padding-top: 1rem;
        padding-bottom: 1.5rem;
        max-width: 100%;
        overflow: visible;
    }
    .hero {
        background: linear-gradient(135deg, rgba(79,70,229,0.25), rgba(6,182,212,0.18));
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 1rem;
        margin: 2rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.18);
        text-align: center;
    }
    .hero h1 {
        margin: 0 0 0.2rem 0;
        font-size: 2.45rem;
        color: white;
        line-height: 1.2;
    }
    .hero p {
        color: var(--muted);
        margin: 0;
        font-size: 0.92rem;
    }
    .card {
        background: rgba(15, 23, 42, 0.9);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 0.7rem 0.8rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.16);
        margin-bottom: 0.4rem;
        height: 100%;
    }
    .card h3, .card h4, .card h5 {
        margin-top: 0;
        margin-bottom: 0.25rem;
    }
    .stButton > button {
        border-radius: 999px;
        background: linear-gradient(90deg, var(--accent), var(--accent-2));
        color: white;
        border: none;
        padding: 0.45rem 0.8rem;
    }
    .stDownloadButton > button {
        border-radius: 999px;
        background: linear-gradient(90deg, var(--accent-2), #22c55e);
        color: white;
        border: none;
        padding: 0.45rem 0.8rem;
    }
    img {
        max-height: 520px;
        object-fit: contain;
        display: block;
        margin: 0 auto;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
        <h1>✨ AI Background Remover</h1>
        <p>Upload a photo, remove the background instantly, and download a clean result for your next project.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "processed_image" not in st.session_state:
    st.session_state.processed_image = None

if "background_mode" not in st.session_state:
    st.session_state.background_mode = "transparent"

if "custom_bg_color" not in st.session_state:
    st.session_state.custom_bg_color = "#ffffff"

if "result_mode" not in st.session_state:
    st.session_state.result_mode = None

if "result_custom_color" not in st.session_state:
    st.session_state.result_custom_color = None


def make_output(image: Image.Image, background_mode: str, custom_color: str) -> Image.Image:
    result = remove(image.convert("RGBA"))

    if background_mode == "transparent":
        return result

    if background_mode == "custom":
        fill_color = ImageColor.getrgb(custom_color) + (255,)
    elif background_mode == "white":
        fill_color = (255, 255, 255, 255)
    elif background_mode == "black":
        fill_color = (0, 0, 0, 255)
    else:
        fill_color = (20, 184, 166, 255)

    fill = Image.new("RGBA", result.size, fill_color)
    fill.paste(result, (0, 0), result)
    return fill.convert("RGBA")

uploaded_file = st.file_uploader(
    "Upload an image",
    type=["png", "jpg", "jpeg", "webp"],
    help="PNG, JPG, JPEG, and WebP files are supported.",
)

if uploaded_file is not None:
    original_image = Image.open(uploaded_file)
    original_image = original_image.convert("RGBA")
    original_width, original_height = original_image.size

    left_col, middle_col, right_col = st.columns([1.1, 0.95, 1.1])

    with left_col:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("Original")
        st.image(original_image, use_container_width=True)
        st.caption(f"Size: {original_width} × {original_height}px")
        st.markdown("</div>", unsafe_allow_html=True)

    with middle_col:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("Options")
        st.caption("Choose the output style.")
        background_mode = st.radio(
            "Output style",
            ["transparent", "white", "black", "teal", "custom"],
            horizontal=False,
            format_func=lambda x: {
                "transparent": "Transparent",
                "white": "White",
                "black": "Black",
                "teal": "Teal",
                "custom": "Custom",
            }[x],
            index=["transparent", "white", "black", "teal", "custom"].index(st.session_state.background_mode),
        )
        st.session_state.background_mode = background_mode

        custom_bg_color = st.color_picker(
            "Choose a custom background color",
            value=st.session_state.custom_bg_color,
            disabled=background_mode != "custom",
            key="custom_bg_color_picker",
        )
        st.session_state.custom_bg_color = custom_bg_color

        st.markdown("---")
        clicked_remove = st.button("Show Result", use_container_width=True)
        if st.button("Reset", use_container_width=True):
            st.session_state.processed_image = None
            st.session_state.result_mode = None
            st.session_state.result_custom_color = None
        st.markdown("</div>", unsafe_allow_html=True)

    with right_col:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("Result")
        if st.session_state.processed_image is not None:
            st.image(st.session_state.processed_image, use_container_width=True)
        else:
            st.info("Your processed image will appear here.")
        st.markdown("</div>", unsafe_allow_html=True)

    should_process = False
    if uploaded_file is not None:
        if st.session_state.processed_image is None:
            should_process = True
        elif st.session_state.result_mode != background_mode or st.session_state.result_custom_color != custom_bg_color:
            should_process = True
        elif clicked_remove:
            should_process = True

    if should_process:
        with st.spinner("Processing image..."):
            try:
                st.session_state.processed_image = make_output(original_image, background_mode, custom_bg_color)
                st.session_state.result_mode = background_mode
                st.session_state.result_custom_color = custom_bg_color
                if clicked_remove:
                    st.success("Background removed successfully.")
            except Exception as e:
                st.error(f"Processing failed: {e}")

    if st.session_state.processed_image is not None:
        output_bytes = BytesIO()
        st.session_state.processed_image.save(output_bytes, format="PNG")
        output_bytes.seek(0)

        st.download_button(
            label="Download PNG",
            data=output_bytes.getvalue(),
            file_name="background_removed.png",
            mime="image/png",
        )
else:
    st.markdown(
        """
        <div class='card'>
            <h3>Get started</h3>
            <p>Choose a photo to begin. The app will remove the background and provide a downloadable result.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )