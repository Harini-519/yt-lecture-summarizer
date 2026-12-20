import streamlit as st
from src.transcript import fetch_transcript
from src.llm_generator import generate_study_material

st.set_page_config(
    page_title="AI YouTube Study Companion",
    page_icon="🎓",
    layout="wide"
)

# Custom CSS for a cleaner, modern UI
st.markdown("""
<style>
    .main-title {
        font-size: 2.3rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        font-size: 1.05rem;
        color: #4B5563;
        margin-bottom: 1.5rem;
    }
    .summary-card {
        background-color: #F0F4FF;
        padding: 1.2rem;
        border-radius: 12px;
        border-left: 5px solid #2563EB;
        margin-bottom: 1rem;
        color: #1F2937;
    }
    .timestamp-badge {
        display: inline-block;
        background-color: #DBEAFE;
        color: #1E40AF;
        padding: 2px 8px;
        border-radius: 6px;
        font-weight: 600;
        font-family: monospace;
        margin-right: 6px;
    }
</style>
""", unsafe_allow_html=True)


def build_downloadable_notes(data: dict, video_url: str, language: str) -> str:
    """Generated study material ni clean downloadable Markdown/text notes ga marustundi."""
    lines = [
        "# AI YouTube Lecture Study Notes",
        f"**Video URL:** {video_url}",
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

    lines.extend(["## Practice Quiz (MCQs)"])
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
        help="Meeru select chesina language lo notes, flashcards & quiz generate avutayi."
    )
    st.divider()
    st.markdown("### 💡 How it works")
    st.markdown(
        "1. Paste any YouTube lecture URL.\n"
        "2. Pick your preferred language.\n"
        "3. Get instant notes, flashcards, quiz & downloadable notes!"
    )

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

col_input, col_btn = st.columns([4, 1], vertical_alignment="bottom")
with col_input:
    video_url = st.text_input(
        "YouTube Video URL:",
        placeholder="https://www.youtube.com/watch?v=...")
    manual_transcript = st.text_area(
    "Or paste transcript manually (useful if YouTube blocks cloud requests):",
    height=150,
    placeholder="Paste YouTube video transcript here..."
)
    
with col_btn:
    generate_clicked = st.button("✨ Generate", type="primary", use_container_width=True)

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
                    st.session_state.video_url = video_url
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
        st.video(st.session_state.video_url)
    with col2:
        st.subheader("Overview")
        st.markdown(f'<div class="summary-card">{data.get("summary", "")}</div>', unsafe_allow_html=True)

        st.subheader("Key Timestamps")
        for item in data.get("timestamps", []):
            st.markdown(
                f'<div style="margin-bottom:6px;"><span class="timestamp-badge">{item["time"]}</span> {item["topic"]}</div>',
                unsafe_allow_html=True
            )

    st.divider()

    tab1, tab2, tab3 = st.tabs(["📝 Revision Notes", "🗂️ Flashcards", "✅ Practice Quiz"])

    with tab1:
        st.subheader("Key Takeaways")
        for point in data.get("key_points", []):
            st.markdown(f"- {point}")

    with tab2:
        st.subheader("Interactive Flashcards")
        for idx, card in enumerate(data.get("flashcards", []), start=1):
            with st.expander(f"Card {idx}: {card['question']}"):
                st.info(card["answer"])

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