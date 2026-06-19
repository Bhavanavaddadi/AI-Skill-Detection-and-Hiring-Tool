from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from api import resume, hr, scraper


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(
    title="AI Skill Detection & Hiring Tool",
    description="Dual-mode AI platform: Career Advisor for job seekers + HR Recruiter for team building",
    version="2.0.0",
    lifespan=lifespan,
)

origins = [o.strip() for o in settings.backend_cors_origins.split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(resume.router, prefix="/api/resume", tags=["Resume Analysis"])
app.include_router(hr.router, prefix="/api/hr", tags=["HR Recruiter"])
app.include_router(scraper.router, prefix="/api/scraper", tags=["Live Scraper & Knowledge Graph"])


@app.get("/health")
async def health():
    try:
        import chromadb
        client = chromadb.HttpClient(host=settings.chroma_host, port=settings.chroma_port)
        client.heartbeat()
        chroma_status = "connected"
    except Exception:
        chroma_status = "unavailable"
    return {"status": "ok", "chroma": chroma_status}
