import os
import json
import re
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

def _parse_json_safely(raw_text: str) -> dict:
    """Response nundi clean JSON extract chesi parse chestundi."""
    text = raw_text.strip()
    # Markdown code fences (```json ... ```) unte teeseyandi
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    
    # Outer { ... } matrame teeskoni parse cheyandi
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1:
        text = text[start : end + 1]
    return json.loads(text)

def generate_study_material(transcript_text: str, language: str = "English") -> dict:
    """Transcript nundi selected language lo summary, timestamps, flashcards & MCQs generate chestundi."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY .env file lo set cheyaledu.")

    client = genai.Client(api_key=api_key)

    trimmed_transcript = transcript_text[:35000]

    prompt = f"""

You are an expert academic tutor. Analyze the following YouTube lecture transcript (with timestamps) and generate structured study material.

IMPORTANT RULES:
1. Write ALL values strictly in **{language}** (for Hindi use clear Devanagari script with common English technical terms like SQL, Table, MySQL where helpful). Keep ALL JSON keys strictly in English.
2. Do NOT use double quotes (") inside any text values (use single quotes ' if needed) so the JSON stays 100% valid.
3. For every flashcard, you MUST fill both "question" and "answer" keys with non-empty text. Never leave them blank.
4. Keep each summary, point, and answer concise so the response completes cleanly.
5. Return ONLY valid JSON with this exact schema:
{{
  "summary": "A clear 3-4 sentence overview of the lecture in {language}.",
  "key_points": [
    "Concise bullet point 1 in {language}",
    "Concise bullet point 2 in {language}"
  ],
  "timestamps": [
    {{"time": "00:00", "topic": "Topic title in {language}"}}
  ],
  "flashcards": [
    {{"question": "Concept question in {language}?", "answer": "Clear short answer in {language}."}}
  ],
  "mcqs": [
    {{
      "question": "Multiple choice question in {language}?",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "answer": "Exact matching option text from options list",
      "explanation": "Short explanation in {language} why this option is correct."
    }}
  ]
}}

Generate 5 to 8 key_points, 4 to 6 key timestamps, 5 flashcards, and 5 MCQs.

Transcript:
{trimmed_transcript}
"""

    last_error = None
    for _ in range(2):
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.2
            )
        )
        try:
            return _parse_json_safely(response.text)
        except json.JSONDecodeError as e:
            last_error = e

    raise ValueError(f"AI valid JSON return cheyaledu: {last_error}")