import streamlit as st

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="My HuggingFace Streamlit App",
    page_icon="🤗",
    layout="centered",
)

# ── Header ────────────────────────────────────────────────────────────────────
st.title("🤗 Streamlit App on HuggingFace Spaces")
st.markdown("Deployed via **GitHub Actions** → **HuggingFace Spaces**")

st.divider()

# ── Sample interactive widget ─────────────────────────────────────────────────
name = st.text_input("Enter your name", placeholder="e.g. Vignesh")
if name:
    st.success(f"Hello, **{name}**! Your app is live on HuggingFace 🚀")

# ── Slider example ────────────────────────────────────────────────────────────
number = st.slider("Pick a number", min_value=1, max_value=100, value=42)
st.info(f"You selected: **{number}**")

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("About")
    st.info(
        "This is a basic Streamlit app automatically deployed "
        "to HuggingFace Spaces using GitHub Actions."
    )
    st.markdown(
        "**Repo:** [GitHub](https://github.com/vigneshitg1cob/streamlit_huggingface)"
    )
