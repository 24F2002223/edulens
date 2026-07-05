"""
Small wrapper around the Gemini API (generateContent) for producing a
plain-language student summary + decision guide for teachers.
"""
import os
import requests

GEMINI_API_URL_TEMPLATE = (
    "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
)


class GeminiError(Exception):
    pass


def _build_prompt(student):
    return f"""You are an assistant helping a school teacher quickly understand a student's overall profile.

Here is the student's data:
- Name: {student.name}
- Class: {student.class_name} {student.section or ''}
- Marks (overall %): {student.marks_percentage}
- Attendance (%): {student.attendance_percentage}
- Assignment completion (%): {student.assignment_completion}
- Class participation (1-10): {student.class_participation}
- Discipline score (1-10): {student.discipline_score}
- Peer collaboration (1-10): {student.peer_collaboration}
- Extracurricular engagement (1-10): {student.extracurricular_engagement}
- Teacher remarks: {student.teacher_remarks or 'None provided'}

Write a response with two short sections, using plain text (no markdown symbols like ** or #):

1. SUMMARY: 3-4 sentences giving a simple, holistic overview of this student, combining
   both academic and behavioral indicators (not just marks/attendance).

2. DECISION GUIDE: 2-4 short, specific, actionable recommendations a teacher or school
   could take next for this student (e.g. mentoring, parent meeting, encouragement,
   enrichment opportunities, counseling referral, etc.) based on the data above.

Keep the tone supportive and constructive, never harsh or judgmental about the student.
"""


def generate_student_summary(student):
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise GeminiError(
            "No Gemini API key found. Please add GEMINI_API_KEY to the .env file and restart the app."
        )

    model = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash").strip()
    url = GEMINI_API_URL_TEMPLATE.format(model=model)

    payload = {
        "contents": [
            {
                "parts": [{"text": _build_prompt(student)}]
            }
        ]
    }

    try:
        resp = requests.post(
            url,
            params={"key": api_key},
            json=payload,
            timeout=30,
        )
    except requests.RequestException as e:
        raise GeminiError(f"Could not reach Gemini API: {e}")

    if resp.status_code != 200:
        raise GeminiError(f"Gemini API returned an error ({resp.status_code}): {resp.text[:300]}")

    data = resp.json()
    try:
        candidates = data["candidates"]
        parts = candidates[0]["content"]["parts"]
        text = "".join(p.get("text", "") for p in parts).strip()
        if not text:
            raise KeyError("empty text")
        return text
    except (KeyError, IndexError, TypeError):
        raise GeminiError("Gemini API response was in an unexpected format.")
