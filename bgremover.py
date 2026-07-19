import streamlit as st
from rembg import remove
from PIL import Image
from io import BytesIO

st.set_page_config(page_title="AI Background Remover", page_icon="🖼️", layout="wide")

st.markdown(
    """
    <style>
    :root {
        --bg: #07111f;
        --panel: rgba(15, 23, 42, 0.9);
        --panel-2: rgba(30, 41, 59, 0.9);
        --accent: #4f46e5;
        --accent-2: #06b6d4;
        --text: #f8fafc;
        --muted: #94a3b8;
        --border: rgba(255,255,255,0.12);
    }
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #020617 0%, #0f172a 45%, #111827 100%);
        color: var(--text);
    }
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2rem;
    }
    .hero {
        background: linear-gradient(135deg, rgba(79,70,229,0.25), rgba(6,182,212,0.18));
        border: 1px solid var(--border);
        border-radius: 22px;
        padding: 1.3rem 1.4rem;
        margin-bottom: 1rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.18);
    }
    .hero h1 {
        margin: 0 0 0.3rem 0;
        font-size: 2rem;
        color: white;
    }
    .hero p {
        color: var(--muted);
        margin: 0;
    }
    .card {
        background: var(--panel);
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 1rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.16);
    }
    .stButton > button {
        border-radius: 999px;
        background: linear-gradient(90deg, var(--accent), var(--accent-2));
        color: white;
        border: none;
        padding: 0.55rem 1rem;
    }
    .stDownloadButton > button {
        border-radius: 999px;
        background: linear-gradient(90deg, var(--accent-2), #22c55e);
        color: white;
        border: none;
        padding: 0.55rem 1rem;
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


def make_output(image: Image.Image, background_mode: str, bg_color: str) -> Image.Image:
    result = remove(image.convert("RGBA"))

    if background_mode == "transparent":
        return result

    fill = Image.new("RGBA", result.size, (255, 255, 255, 255))
    if bg_color == "black":
        fill = Image.new("RGBA", result.size, (0, 0, 0, 255))
    elif bg_color == "blue":
        fill = Image.new("RGBA", result.size, (20, 184, 166, 255))

    fill.paste(result, (0, 0), result)
    return fill.convert("RGBA")


with st.sidebar:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.header("Options")
    st.caption("Fine-tune the output for your use case.")
    background_mode = st.selectbox(
        "Output style",
        ["transparent", "white", "black", "blue"],
        format_func=lambda x: {
            "transparent": "Transparent PNG",
            "white": "White background",
            "black": "Black background",
            "blue": "Teal background",
        }[x],
    )
    st.caption("Tip: Transparent PNGs work best for product photos and logos.")
    st.markdown("</div>", unsafe_allow_html=True)

uploaded_file = st.file_uploader(
    "Upload an image",
    type=["png", "jpg", "jpeg", "webp"],
    help="PNG, JPG, JPEG, and WebP files are supported.",
)

if uploaded_file is not None:
    original_image = Image.open(uploaded_file)
    original_image = original_image.convert("RGBA")
    original_width, original_height = original_image.size

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("Original")
        st.image(original_image, use_container_width=True)
        st.caption(f"Size: {original_width} × {original_height}px")
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("Result")
        if st.session_state.processed_image is not None:
            st.image(st.session_state.processed_image, use_container_width=True)
        else:
            st.info("Click the button below to remove the background.")
        st.markdown("</div>", unsafe_allow_html=True)

    action_col1, action_col2 = st.columns([1, 1])
    with action_col1:
        if st.button("Remove Background", use_container_width=True):
            with st.spinner("Processing image..."):
                try:
                    st.session_state.processed_image = make_output(
                        original_image,
                        background_mode,
                        background_mode,
                    )
                    st.success("Background removed successfully.")
                except Exception as e:
                    st.error(f"Processing failed: {e}")
    with action_col2:
        if st.button("Reset", use_container_width=True):
            st.session_state.processed_image = None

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