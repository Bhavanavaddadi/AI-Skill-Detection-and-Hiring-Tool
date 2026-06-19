import io
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
from google.genai.errors import ServerError, ClientError

from services.resume_parser import parse_resume
from agents.career_agent import analyze_career, stream_career_analysis, analyze_projects
from agents.course_agent import recommend_courses

router = APIRouter()


@router.post("/analyze")
async def analyze_resume(
    file: UploadFile = File(...),
    target_role: str = Form(default=""),
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    contents = await file.read()
    try:
        resume_text = parse_resume(io.BytesIO(contents))
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Failed to parse PDF: {str(e)}")

    if len(resume_text.strip()) < 50:
        raise HTTPException(status_code=422, detail="PDF appears to be empty or unreadable.")

    try:
        result = analyze_career(resume_text, target_role=target_role)
    except (ServerError, ClientError, RuntimeError) as e:
        raise HTTPException(
            status_code=503,
            detail="All Gemini models are rate-limited or unavailable. Please try again in a minute.",
        )
    return result


@router.post("/stream")
async def stream_resume_analysis(
    file: UploadFile = File(...),
    target_role: str = Form(default=""),
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    contents = await file.read()
    try:
        resume_text = parse_resume(io.BytesIO(contents))
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Failed to parse PDF: {str(e)}")

    return StreamingResponse(
        stream_career_analysis(resume_text, target_role=target_role),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@router.post("/projects")
async def analyze_resume_projects(
    file: UploadFile = File(...),
    target_role: str = Form(default=""),
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    contents = await file.read()
    try:
        resume_text = parse_resume(io.BytesIO(contents))
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Failed to parse PDF: {str(e)}")

    if len(resume_text.strip()) < 50:
        raise HTTPException(status_code=422, detail="PDF appears to be empty or unreadable.")

    try:
        result = analyze_projects(resume_text, target_role=target_role)
    except (ServerError, ClientError, RuntimeError) as e:
        raise HTTPException(
            status_code=503,
            detail="Gemini is rate-limited or unavailable. Please try again in a minute.",
        )
    return result


@router.post("/courses")
async def get_courses(missing_skills: list[str]):
    if not missing_skills:
        raise HTTPException(status_code=400, detail="Provide at least one skill.")
    courses = recommend_courses(missing_skills)
    return {"courses": courses}
