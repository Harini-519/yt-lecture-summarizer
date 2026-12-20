# 🎓 AI YouTube Lecture Summarizer

An AI-powered web application that converts YouTube lectures into concise summaries, key timestamps, interactive flashcards, and self-check practice quizzes in multiple languages.

**Live App:** [harini-yt-summarizer.streamlit.app](https://harini-yt-summarizer.streamlit.app)

## ✨ Features
- **Smart Summaries:** Generates structured overviews and key takeaways from long lectures.
- **Key Timestamps:** Highlights important topics with timestamps for quick revision.
- **Interactive Flashcards:** Click-to-reveal Q&A cards for active recall.
- **Practice Quiz (MCQs):** Self-check quizzes with instant explanations and score tracking.
- **Multi-language Support:** English, Telugu, Hindi, Tamil, Kannada, and Malayalam.
- **Downloadable Notes:** Export study material as a clean Markdown file.
- **Manual Transcript Fallback:** Paste transcripts directly if YouTube blocks cloud requests.

## 🛠️ Tech Stack
- **Frontend & Deployment:** Streamlit, Streamlit Cloud
- **AI Model:** Google Gemini API (`google-generative-ai`)
- **Transcript Extraction:** `youtube-transcript-api`
- **Language:** Python