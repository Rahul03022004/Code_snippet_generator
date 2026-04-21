import streamlit as st
from agent import generate_snippet, refine_snippet
import re

# ── Page config ────────────────────────────────────────────────
st.set_page_config(
    page_title="Code Snippet Generator",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS (White Theme) ───────────────────────────────────
st.markdown("""
<style>
    .stApp {
        background-color: #ffffff;
    }

    [data-testid="stSidebar"] {
        background-color: #f6f8fa;
        border-right: 1px solid #e1e4e8;
    }

    h1, h2, h3, label, p, span {
        color: #24292f !important;
    }

    .stTextArea textarea, .stTextInput input {
        background-color: #f6f8fa !important;
        border: 1px solid #d0d7de !important;
        color: #24292f !important;
        border-radius: 6px;
    }

    .stMarkdown pre {
        background-color: #f6f8fa !important;
        border: 1px solid #d0d7de;
        border-radius: 8px;
    }

    .stButton > button {
        background: linear-gradient(135deg, #238636, #2ea043);
        color: white;
        border: none;
        border-radius: 6px;
        font-weight: 600;
        width: 100%;
        padding: 0.6rem 1.2rem;
        font-size: 1rem;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #2ea043, #3fb950);
        transform: translateY(-1px);
    }

    [data-testid="stSidebar"] h1 {
        color: #24292f !important;
    }

    .stMarkdown p, .stCaption {
        color: #57606a !important;
    }

    .streamlit-expanderHeader {
        color: #24292f !important;
        background-color: #f6f8fa !important;
        border: 1px solid #e1e4e8 !important;
        border-radius: 6px;
    }

    .stAlert {
        background-color: #fff8c5 !important;
        border: 1px solid #d4a72c !important;
        color: #24292f !important;
        border-radius: 6px;
    }

    .stRadio label, .stToggle label {
        color: #24292f !important;
    }

    .stSelectbox > div > div {
        background-color: #f6f8fa !important;
        border: 1px solid #d0d7de !important;
        color: #24292f !important;
    }

    hr {
        border-color: #e1e4e8 !important;
    }
</style>
""", unsafe_allow_html=True)

# ── Session state init ─────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []
if "last_output" not in st.session_state:
    st.session_state.last_output = ""
if "last_language" not in st.session_state:
    st.session_state.last_language = "Python"

# ── Sidebar ────────────────────────────────────────────────────
with st.sidebar:
    st.title("Code Snippet Generator")
    st.markdown("---")

    language = st.selectbox("Language", [
        "Python", "JavaScript", "TypeScript", "Go", "Rust",
        "Java", "C++", "C#", "Ruby", "Kotlin", "Swift",
        "PHP", "Bash", "SQL", "HTML/CSS", "R", "Dart"
    ])

    style = st.radio("Code Style", ["clean", "verbose", "minimal"])

    include_comments = st.toggle("Include Comments", value=True)

    st.markdown("---")
    st.markdown("### History")
    if st.session_state.history:
        for i, item in enumerate(reversed(st.session_state.history[-5:])):
            with st.expander(f"#{len(st.session_state.history)-i}: {item['description'][:35]}..."):
                st.code(item["output"][:300] + "...", language=item["language"].lower())
    else:
        st.caption("No history yet.")

# ── Main area ──────────────────────────────────────────────────
st.title("Code Snippet Generator")
st.markdown("Describe what you want to build, pick a language, and get production-ready code instantly.")

col1, col2 = st.columns([3, 1])

with col1:
    description = st.text_area(
        "Describe your code snippet",
        placeholder="e.g. A function that fetches data from a REST API with retry logic and exponential backoff",
        height=120
    )

with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    generate_btn = st.button("Generate", use_container_width=True)
    clear_btn = st.button("Clear", use_container_width=True)

if clear_btn:
    st.session_state.last_output = ""
    st.rerun()

# ── Generate ───────────────────────────────────────────────────
if generate_btn and description.strip():
    st.markdown("---")
    st.markdown(f"**Generating {language} snippet...**")

    output_placeholder = st.empty()
    full_output = ""

    with st.spinner(""):
        for chunk in generate_snippet(description, language, style, include_comments, stream=True):
            full_output += chunk
            output_placeholder.markdown(full_output)

    st.session_state.last_output = full_output
    st.session_state.last_language = language
    st.session_state.history.append({
        "description": description,
        "language": language,
        "output": full_output
    })

elif generate_btn:
    st.warning("Please enter a description first.")

# ── Show last output + refine ──────────────────────────────────
if st.session_state.last_output:
    if not generate_btn:
        st.markdown("---")
        st.markdown("### Last Generated Snippet")
        st.markdown(st.session_state.last_output)

    st.markdown("---")
    st.markdown("### Refine Snippet")

    feedback = st.text_input(
        "What would you like to change?",
        placeholder="e.g. Add error handling, make it async, add type hints..."
    )

    if st.button("Refine") and feedback.strip():
        code_match = re.search(r"```[\w/]*\n(.*?)```", st.session_state.last_output, re.DOTALL)
        code_to_refine = code_match.group(1) if code_match else st.session_state.last_output

        st.markdown("**Refining...**")
        refined_placeholder = st.empty()
        refined_output = ""

        for chunk in refine_snippet(code_to_refine, feedback, st.session_state.last_language):
            refined_output += chunk
            refined_placeholder.markdown(refined_output)

        st.session_state.last_output = refined_output
        st.session_state.history.append({
            "description": f"[Refined] {feedback}",
            "language": st.session_state.last_language,
            "output": refined_output
        })