import json
import re
from typing import List

from google import genai
from google.genai import types
from google.genai.errors import ServerError, ClientError

from config import settings

_client = genai.Client(api_key=settings.gemini_api_key)

_MODEL_FALLBACKS = ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"]


def _generate_with_fallback(prompt: str, config: types.GenerateContentConfig) -> any:
    last_exc = None
    for model in _MODEL_FALLBACKS:
        try:
            return _client.models.generate_content(model=model, contents=prompt, config=config)
        except (ServerError, ClientError) as e:
            if e.code in (429, 503):
                print(f"[gemini] {model} returned {e.code}, trying next model...")
                last_exc = e
                continue
            raise
    raise last_exc or RuntimeError("All Gemini models unavailable")

_TEAM_PROMPT = """You are an expert engineering manager and HR strategist.
Given this project description, generate the ideal team structure.

Project Description:
{description}

Return a JSON array of role objects:
[
  {{
    "role": "<job title>",
    "level": "<Junior/Mid/Senior/Lead>",
    "headcount": <integer>,
    "responsibilities": ["<resp1>", "<resp2>", "<resp3>"],
    "required_skills": ["<skill1>", "<skill2>", "<skill3>", "<skill4>", "<skill5>"],
    "nice_to_have": ["<skill1>", "<skill2>"]
  }}
]

Generate 3-6 roles appropriate for the project scope."""

_BENCHMARK_PROMPT = """You are a technical recruiter evaluating a candidate for multiple roles.

Team Structure:
{team_structure}

Candidate Resume:
{resume_text}

For each role in the team structure, evaluate the candidate's fit.
Return a JSON array:
[
  {{
    "role": "<role title>",
    "fit_score": <integer 0-100>,
    "verdict": "<Strong Fit | Good Fit | Partial Fit | Not a Fit>",
    "matched_skills": ["<skill>"],
    "missing_skills": ["<skill>"],
    "strengths": "<one sentence>",
    "recommendation": "<one sentence hiring recommendation>"
  }}
]"""


def generate_team_structure(project_description: str) -> List[dict]:
    prompt = _TEAM_PROMPT.format(description=project_description)
    response = _generate_with_fallback(
        prompt,
        types.GenerateContentConfig(response_mime_type="application/json", temperature=0.3),
    )

    try:
        result = json.loads(response.text)
        return result if isinstance(result, list) else result.get("roles", [])
    except json.JSONDecodeError:
        match = re.search(r'\[.*\]', response.text, re.DOTALL)
        if match:
            return json.loads(match.group())
        return []


def benchmark_candidate(team_structure: List[dict], resume_text: str) -> List[dict]:
    prompt = _BENCHMARK_PROMPT.format(
        team_structure=json.dumps(team_structure, indent=2),
        resume_text=resume_text[:3000],
    )
    response = _generate_with_fallback(
        prompt,
        types.GenerateContentConfig(response_mime_type="application/json", temperature=0.3),
    )

    try:
        result = json.loads(response.text)
        return result if isinstance(result, list) else result.get("evaluations", [])
    except json.JSONDecodeError:
        match = re.search(r'\[.*\]', response.text, re.DOTALL)
        if match:
            return json.loads(match.group())
        return []
