import re
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound

def extract_video_id(url: str) -> str | None:
    """YouTube URL nundi 11-character Video ID extract chestundi."""
    patterns = [
        r"(?:v=|\/)([0-9A-Za-z_-]{11}).*",
        r"youtu\.be\/([0-9A-Za-z_-]{11})",
        r"youtube\.com\/shorts\/([0-9A-Za-z_-]{11})",
        r"youtube\.com\/live\/([0-9A-Za-z_-]{11})"
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

def format_timestamp(seconds: float) -> str:
    """Seconds ni MM:SS or HH:MM:SS format lo marustundi."""
    total_seconds = int(seconds)
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"

def fetch_transcript(video_url: str) -> dict:
    """Transcript text + timestamps return chestundi (Any available language)."""
    video_id = extract_video_id(video_url)
    if not video_id:
        return {"success": False, "error": "Invalid YouTube URL. Please check the link."}

    try:
        api = YouTubeTranscriptApi()
        try:
            # First try English captions
            transcript_data = api.fetch(video_id, languages=["en", "en-IN", "en-US"])
        except NoTranscriptFound:
            # English lekapothe available unna edaina language (Hindi, Telugu, etc.) fetch cheyi
            transcript_list = api.list(video_id)
            first_transcript = next(iter(transcript_list))
            transcript_data = first_transcript.fetch()

        formatted_lines = []
        for entry in transcript_data:
            time_str = format_timestamp(entry.start)
            formatted_lines.append(f"[{time_str}] {entry.text}")

        full_text = "\n".join(formatted_lines)
        return {
            "success": True,
            "video_id": video_id,
            "transcript": full_text
        }
    except TranscriptsDisabled:
        return {
            "success": False,
            "error": "Ee video creator captions/subtitles ni disable chesaru."
        }
    except Exception as e:
        return {"success": False, "error": f"Error fetching transcript: {str(e)}"}