import json
import re

from google import genai
from google.genai import types

from config import settings

_client = genai.Client(api_key=settings.gemini_api_key)

_SCHEMA = """{
  "skills": ["list of technical and soft skills"],
  "roles": ["current and past job titles"],
  "education": ["degrees and institutions"],
  "years_experience": 0,
  "industries": ["industries worked in"],
  "certifications": ["certifications if any"]
}"""

_PROMPT = """Extract structured information from this resume text.
Return ONLY valid JSON matching this schema exactly:
{schema}

Resume text:
{resume_text}"""


def extract_entities(resume_text: str) -> dict:
    prompt = _PROMPT.format(schema=_SCHEMA, resume_text=resume_text[:4000])
    response = _client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.1,
        ),
    )
    try:
        return json.loads(response.text)
    except json.JSONDecodeError:
        match = re.search(r'\{.*\}', response.text, re.DOTALL)
        if match:
            return json.loads(match.group())
        return {"skills": [], "roles": [], "education": [], "years_experience": 0, "industries": [], "certifications": []}
