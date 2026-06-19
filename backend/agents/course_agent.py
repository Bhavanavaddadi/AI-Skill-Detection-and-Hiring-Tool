import json
import re
from typing import List

from google import genai
from google.genai import types

from config import settings

_client = genai.Client(api_key=settings.gemini_api_key)

_COURSE_TOOL = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="get_course_recommendations",
            description="Get structured course recommendations for a list of skills to learn",
            parameters=types.Schema(
                type="OBJECT",
                properties={
                    "courses": types.Schema(
                        type="ARRAY",
                        items=types.Schema(
                            type="OBJECT",
                            properties={
                                "skill": types.Schema(type="STRING"),
                                "course_name": types.Schema(type="STRING"),
                                "platform": types.Schema(type="STRING"),
                                "level": types.Schema(type="STRING"),
                                "estimated_hours": types.Schema(type="INTEGER"),
                                "why_recommended": types.Schema(type="STRING"),
                            },
                            required=["skill", "course_name", "platform", "level", "estimated_hours", "why_recommended"],
                        ),
                    )
                },
                required=["courses"],
            ),
        )
    ]
)

_PROMPT = """You are a learning path expert. A candidate needs to learn these skills: {skills}.

Use the get_course_recommendations tool to return specific, high-quality course recommendations.
For each skill, recommend the single best course available on Coursera, Udemy, edX, Google, or LinkedIn Learning.
Include practical, in-demand courses that employers value."""


def recommend_courses(missing_skills: List[str]) -> List[dict]:
    if not missing_skills:
        return []

    prompt = _PROMPT.format(skills=", ".join(missing_skills[:8]))

    response = _client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            tools=[_COURSE_TOOL],
            temperature=0.2,
        ),
    )

    # Extract function call result (tool calling pattern)
    for part in response.candidates[0].content.parts:
        if part.function_call:
            args = dict(part.function_call.args)
            courses = args.get("courses", [])
            return [dict(c) for c in courses]

    # Fallback: JSON parse from text
    try:
        text = response.text
        match = re.search(r'\[.*\]', text, re.DOTALL)
        if match:
            return json.loads(match.group())
    except Exception:
        pass

    return []
