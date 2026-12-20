import re
import streamlit as st
from src.transcript import fetch_transcript
from src.llm_generator import generate_study_material

st.set_page_config(
    page_title="AI YouTube Study Companion",
    page_icon="🎓",
    layout="wide"
)

# Custom CSS for a sleek, modern UI + Soft Gradient Background
st.markdown("""
<style>
    /* Soft Pastel Glow (Mesh Gradient) Background */
        .stApp {
        background-color: #F8FAFC;
        background-image:
        radial-gradient(at 0% 0%, rgba(199, 210, 254, 0.55) 0px, transparent 50%),
        radial-gradient(at 100% 0%, rgba(233, 213, 255, 0.55) 0px, transparent 50%),
        radial-gradient(at 50% 100%, rgba(224, 242, 254, 0.55) 0px, transparent 50%);
        background-attachment: fixed;
    }
    
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #EEF2FF 0%, #F5F3FF 55%, #FFFFFF 100%);
        border-right: 1px solid #C7D2FE;
        box-shadow: 2px 0 12px rgba(79, 70, 229, 0.08);
    }
    [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
        color: #3730A3 !important;
    }
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] li {
        color: #334155 !important;
    }
    /* Gradient Main Title */
    .main-title {
        font-size: 2.5rem;
        font-weight: 800;
        background: linear-gradient(90deg, #1E3A8A, #4F46E5, #7C3AED);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.25rem;
    }
    .sub-title {
        font-size: 1.05rem;
        color: #4B5563;
        margin-bottom: 1.4rem;
    }
    /* Overview Card */
    .summary-card {
        background: linear-gradient(135deg, #FFFFFF 0%, #EEF2FF 100%);
        padding: 1.3rem 1.5rem;
        border-radius: 14px;
        border-left: 5px solid #4F46E5;
        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.08);
        margin-bottom: 1.2rem;
        color: #1F2937;
        line-height: 1.6;
    }
    /* Equal-Height Feature Cards with Hover Effect */
    .feature-card {
        background: linear-gradient(135deg, #FFFFFF 0%, #EEF2FF 100%);
        padding: 1.5rem 1.3rem;
        border-radius: 14px;
        border-left: 5px solid #4F46E5;
        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.08);
        text-align: center;
        min-height: 175px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .feature-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 10px 22px rgba(79, 70, 229, 0.16);
    }
    .feature-card h3 {
        font-size: 1.15rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.45rem;
    }
    .feature-card p {
        color: #4B5563;
        font-size: 0.93rem;
        margin: 0;
        line-height: 1.45;
    }
    /* Timestamp Pills */
    .timestamp-row {
        display: flex;
        align-items: center;
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        padding: 8px 12px;
        border-radius: 10px;
        margin-bottom: 8px;
        color: #1E293B;
    }
    .timestamp-badge {
        display: inline-block;
        background-color: #DBEAFE;
        color: #1E40AF;
        padding: 3px 9px;
        border-radius: 6px;
        font-weight: 700;
        font-family: monospace;
        margin-right: 10px;
        font-size: 0.85rem;
        white-space: nowrap;
    }
    /* Matching Indigo-Purple Primary Button */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #4F46E5, #7C3AED) !important;
        border: none !important;
        color: #FFFFFF !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 10px rgba(79, 70, 229, 0.25) !important;
        transition: all 0.2s ease-in-out !important;
    }
    div.stButton > button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 16px rgba(124, 58, 237, 0.35) !important;
        opacity: 0.95;
    }
    /* Note bullets spacing */
    .note-card {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 10px;
        padding: 10px 14px;
        margin-bottom: 8px;
        color: #111827;
    }
</style>
""", unsafe_allow_html=True)


def extract_video_id(url: str) -> str | None:
    """Extracts the 11-character YouTube video ID for thumbnail preview."""
    if not url:
        return None
    patterns = [
        r"(?:v=|\/)([0-9A-Za-z_-]{11}).*",
        r"youtu\.be\/([0-9A-Za-z_-]{11})",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def build_downloadable_notes(data: dict, video_url: str, language: str) -> str:
    """Formats generated study material into downloadable Markdown notes."""
    lines = [
        "# AI YouTube Lecture Study Notes",
        f"**Video URL:** {video_url or 'Manual Transcript Input'}",
        f"**Language:** {language}",
        "",
        "## Overview",
        data.get("summary", ""),
        "",
        "## Key Timestamps",
    ]
    for item in data.get("timestamps", []):
        lines.append(f"- `{item['time']}` — {item['topic']}")

    lines.extend(["", "## Key Takeaways"])
    for point in data.get("key_points", []):
        lines.append(f"- {point}")

    lines.extend(["", "## Flashcards"])
    for idx, card in enumerate(data.get("flashcards", []), start=1):
        q = card.get("question") or card.get("front") or "N/A"
        a = card.get("answer") or card.get("back") or "N/A"
        lines.append(f"**{idx}. Q:** {q}")
        lines.append(f"   **A:** {a}")
        lines.append("")

    lines.extend(["", "## Practice Quiz (MCQs)"])
    for idx, mcq in enumerate(data.get("mcqs", []), start=1):
        lines.append(f"**Q{idx}. {mcq['question']}**")
        for opt in mcq.get("options", []):
            lines.append(f"- {opt}")
        lines.append(f"- **Answer:** {mcq.get('answer', '')}")
        lines.append(f"- **Explanation:** {mcq.get('explanation', '')}")
        lines.append("")

    return "\n".join(lines)


# Sidebar Controls
with st.sidebar:
    st.header("⚙️ Study Settings")
    language = st.selectbox(
        "Output Language:",
        ["English", "Telugu", "Hindi", "Tamil", "Kannada", "Malayalam"],
        help="Select the language for your generated notes, flashcards, and quiz."
    )
    st.divider()
    st.markdown("### 💡 How it works")
    st.markdown(
        "1. Paste any YouTube lecture URL.\n"
        "2. Pick your preferred language.\n"
        "3. Get instant notes, flashcards, quiz & downloadable notes!"
    )
    st.divider()
    st.caption("☁️ **Tip for Cloud Users:** If YouTube blocks automatic fetching, open the manual transcript box below the URL bar and paste the video transcript.")

# Main Header
st.markdown('<div class="main-title">🎓 AI YouTube Lecture Summarizer</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Turn any YouTube lecture into concise notes, flashcards, and quizzes — in your preferred language.</div>', unsafe_allow_html=True)

# Session state
if "study_data" not in st.session_state:
    st.session_state.study_data = None
if "video_url" not in st.session_state:
    st.session_state.video_url = ""
if "selected_lang" not in st.session_state:
    st.session_state.selected_lang = "English"

# Input Bar
col_input, col_btn = st.columns([4, 1], vertical_alignment="bottom")
with col_input:
    video_url = st.text_input(
        "YouTube Video URL:",
        placeholder="https://www.youtube.com/watch?v=..."
    )
with col_btn:
    generate_clicked = st.button("✨ Generate", type="primary", use_container_width=True)

# Collapsible Manual Transcript Fallback (keeps UI clean!)
with st.expander("📋 Or paste transcript manually (for Cloud / blocked videos)"):
    manual_transcript = st.text_area(
        "Paste YouTube video transcript here:",
        height=150,
        placeholder="On YouTube: click '...more' in the video description → 'Show transcript' → copy & paste here...",
        label_visibility="collapsed"
    )

# Live Thumbnail Preview (before generating)
preview_vid_id = extract_video_id(video_url)
if preview_vid_id and not st.session_state.study_data:
    _, thumb_col, _ = st.columns([1, 2, 1])
    with thumb_col:
        st.image(
            f"https://img.youtube.com/vi/{preview_vid_id}/hqdefault.jpg",
            caption="Video detected — ready to generate study material!",
            use_container_width=True
        )

# Empty state feature cards (shown before generating)
if not st.session_state.study_data and not preview_vid_id:
    st.markdown("<br>", unsafe_allow_html=True)
    f1, f2, f3 = st.columns(3, gap="medium")
    with f1:
        st.markdown(
            '<div class="feature-card">'
            '<h3>📝 Smart Summaries</h3>'
            '<p>Converts long lectures into concise notes and key timestamps within seconds.</p>'
            '</div>',
            unsafe_allow_html=True
        )
    with f2:
        st.markdown(
            '<div class="feature-card">'
            '<h3>🗂️ Interactive Flashcards</h3>'
            '<p>Generates click-to-reveal Q&A cards designed for faster active recall.</p>'
            '</div>',
            unsafe_allow_html=True
        )
    with f3:
        st.markdown(
            '<div class="feature-card">'
            '<h3>✅ Practice Quiz</h3>'
            '<p>Creates self-check MCQs with instant explanations and automatic score tracking.</p>'
            '</div>',
            unsafe_allow_html=True
        )

# Generate Logic
if generate_clicked:
    if not video_url.strip() and not manual_transcript.strip():
        st.warning("Please paste a valid YouTube URL or paste the transcript manually.")
    else:
        if manual_transcript.strip():
            result = {
                "success": True,
                "transcript": manual_transcript.strip()
            }
        else:
            with st.spinner("1/2: Fetching transcript from YouTube..."):
                result = fetch_transcript(video_url)

        if not result["success"]:
            st.error(result["error"])
        else:
            with st.spinner(f"2/2: Generating study material in {language}..."):
                try:
                    data = generate_study_material(result["transcript"], language=language)
                    st.session_state.study_data = data
                    st.session_state.video_url = video_url.strip()
                    st.session_state.selected_lang = language
                    st.success(f"Study material ready in {language}!")
                except Exception as e:
                    st.error(f"AI Generation failed: {str(e)}")

# Display results
if st.session_state.study_data:
    data = st.session_state.study_data

    # Top bar: Language badge + Download Notes button
    top_left, top_right = st.columns([3, 1.2], vertical_alignment="center")
    with top_left:
        st.caption(f"🌐 Showing study material in: **{st.session_state.selected_lang}**")
    with top_right:
        notes_content = build_downloadable_notes(
            data, st.session_state.video_url, st.session_state.selected_lang
        )
        st.download_button(
            label="📥 Download Notes",
            data=notes_content.encode("utf-8"),
            file_name=f"study_notes_{st.session_state.selected_lang.lower()}.md",
            mime="text/markdown",
            use_container_width=True
        )

    col1, col2 = st.columns([1, 1.3], gap="large")
    with col1:
        if st.session_state.video_url:
            st.video(st.session_state.video_url)
        else:
            st.info("Generated from manual transcript input.")
    with col2:
        st.subheader("📌 Overview")
        st.markdown(f'<div class="summary-card">{data.get("summary", "")}</div>', unsafe_allow_html=True)

        st.subheader("⏱️ Key Timestamps")
        for item in data.get("timestamps", []):
            st.markdown(
                f'<div class="timestamp-row"><span class="timestamp-badge">{item["time"]}</span> {item["topic"]}</div>',
                unsafe_allow_html=True
            )

    st.divider()

    tab1, tab2, tab3 = st.tabs(["📝 Revision Notes", "🗂️ Flashcards", "✅ Practice Quiz"])

    with tab1:
        st.subheader("Key Takeaways")
        for point in data.get("key_points", []):
            st.markdown(f'<div class="note-card">• {point}</div>', unsafe_allow_html=True)

    with tab2:
        st.subheader("Interactive Flashcards")
        for idx, card in enumerate(data.get("flashcards", []), start=1):
            q = card.get("question") or card.get("front") or "N/A"
            a = card.get("answer") or card.get("back") or "N/A"
            with st.expander(f"Card {idx}: {q}"):
                st.info(a)

    with tab3:
        st.subheader("Self-Check Quiz")
        mcqs = data.get("mcqs", [])
        score = 0
        answered = 0

        for idx, mcq in enumerate(mcqs, start=1):
            st.markdown(f"**Q{idx}. {mcq['question']}**")
            choice = st.radio(
                "Select an option:",
                mcq["options"],
                key=f"mcq_{st.session_state.selected_lang}_{idx}",
                index=None
            )
            if choice:
                answered += 1
                if choice == mcq["answer"]:
                    score += 1
                    st.success(f"Correct! {mcq['explanation']}")
                else:
                    st.error(f"Wrong. Correct answer: **{mcq['answer']}** — {mcq['explanation']}")
            st.write("")

        if answered == len(mcqs) and len(mcqs) > 0:
            st.info(f"🏆 **Your Quiz Score:** {score} / {len(mcqs)}")