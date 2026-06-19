import io
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from pydantic import BaseModel
from typing import List
from google.genai.errors import ServerError, ClientError

from services.resume_parser import parse_resume
from agents.hr_agent import generate_team_structure, benchmark_candidate

router = APIRouter()


class TeamRequest(BaseModel):
    project_description: str


@router.post("/team")
async def get_team_structure(request: TeamRequest):
    if len(request.project_description.strip()) < 20:
        raise HTTPException(status_code=400, detail="Project description is too short.")

    try:
        team = generate_team_structure(request.project_description)
    except (ServerError, ClientError, RuntimeError):
        raise HTTPException(
            status_code=503,
            detail="All Gemini models are rate-limited or unavailable. Please try again in a minute.",
        )
    return {"team_structure": team}


@router.post("/benchmark")
async def benchmark_resume(
    file: UploadFile = File(...),
    team_structure: str = Form(...),
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    contents = await file.read()
    try:
        resume_text = parse_resume(io.BytesIO(contents))
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Failed to parse PDF: {str(e)}")

    import json
    try:
        team = json.loads(team_structure)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid team_structure JSON.")

    try:
        results = benchmark_candidate(team, resume_text)
    except (ServerError, ClientError, RuntimeError):
        raise HTTPException(
            status_code=503,
            detail="All Gemini models are rate-limited or unavailable. Please try again in a minute.",
        )
    return {"benchmark_results": results, "resume_preview": resume_text[:300] + "..."}
