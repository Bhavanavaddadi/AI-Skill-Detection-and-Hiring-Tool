# AI Career Intelligence Platform

A full-stack, production-ready AI platform with **dual modes** — Career Advisor for job seekers and HR Recruiter for hiring teams. Built with Gemini 2.5 Flash, ChromaDB vector search, multi-agent pipelines, and real-time streaming.

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                  Docker Compose                      │
│                                                      │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────┐ │
│  │   Frontend   │  │   Backend    │  │ ChromaDB  │ │
│  │ React+Vite   │→ │  FastAPI     │→ │  Vector   │ │
│  │ Tailwind CSS │  │  Gemini 2.5  │  │    DB     │ │
│  │ Framer Motion│  │  Multi-Agent │  │           │ │
│  │  Port 3000   │  │  Port 8000   │  │ Port 8001 │ │
│  └──────────────┘  └──────────────┘  └───────────┘ │
└─────────────────────────────────────────────────────┘
```

## AI Stack (2025)

| Component | Technology | Details |
|-----------|-----------|---------|
| LLM | Gemini 2.5 Flash | Structured JSON output, streaming, tool calling |
| Embeddings | text-embedding-004 | Google's latest 768-dim embedding model |
| Vector DB | ChromaDB 0.5 | Cosine similarity, Docker-native, persistent |
| Agents | Multi-Agent Pipeline | CareerAgent · HRAgent · CourseAgent |
| Retrieval | Agentic RAG | Self-refining queries, score-based reranking |
| Streaming | FastAPI SSE | Real-time token-by-token response streaming |

## Features

### Career Advisor Mode (Job Seekers)
- Upload PDF resume → AI extracts skills, roles, education via Gemini structured output
- Semantic vector search across 40+ job roles in ChromaDB
- Readiness score (0–100) with animated circular gauge
- Skill gap analysis: strengths vs. missing skills
- 5-year career path visualization with milestones
- Agentic course recommendations via Gemini tool calling
- Real-time streaming analysis (ChatGPT-style)

### HR Recruiter Mode (Hiring Teams)
- Input project description → AI generates optimal team structure
- Role cards with responsibilities, required skills, headcount
- Upload candidate resume → AI benchmarks against every role
- Per-role fit scores (0–100) with verdict: Strong/Good/Partial/Not a Fit
- Matched and missing skills per role

## Quick Start

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed
- Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey) (free tier works)

### Setup

```bash
# 1. Clone the repo
git clone <repo-url>
cd AI-Skill-Detection-and-Hiring-Tool

# 2. Configure environment
cp .env.example .env
# Edit .env and set your GEMINI_API_KEY

# 3. Start everything (no other installation needed)
docker compose up --build
```

### Access
| Service | URL |
|---------|-----|
| App | http://localhost:3000 |
| API Docs | http://localhost:8000/docs |
| Health | http://localhost:8000/health |
| ChromaDB | http://localhost:8001 |

The first startup seeds ChromaDB with 40+ job roles — takes ~2 minutes. Subsequent starts are instant (data persists in Docker volume).

## API Reference

```
POST /api/resume/analyze      Upload PDF → structured career analysis JSON
POST /api/resume/stream       Upload PDF → SSE streaming career analysis
POST /api/resume/courses      Missing skills list → course recommendations
POST /api/hr/team             Project description → team structure JSON
POST /api/hr/benchmark        PDF + team structure → per-role fit scores
GET  /health                  Service health + ChromaDB connection status
```

## Project Structure

```
├── backend/
│   ├── agents/
│   │   ├── career_agent.py      # Multi-step career analysis (streaming + JSON)
│   │   ├── hr_agent.py          # Team generation + candidate benchmarking
│   │   └── course_agent.py      # Tool-calling course recommendation agent
│   ├── services/
│   │   ├── resume_parser.py     # pdfplumber PDF extraction
│   │   ├── entity_extractor.py  # Gemini structured entity extraction
│   │   └── skill_matcher.py     # ChromaDB semantic search + agentic refinement
│   ├── api/
│   │   ├── resume.py            # Resume analysis endpoints
│   │   └── hr.py                # HR recruiting endpoints
│   └── scripts/
│       └── seed_db.py           # ChromaDB initialization (40+ roles)
├── frontend/
│   └── src/
│       ├── pages/               # Landing · CareerAdvisor · HRRecruiter
│       └── components/          # ReadinessScore · SkillGapCard · CareerTimeline · ...
├── docker-compose.yml
└── .env.example
```

## Tech Stack

**Backend:** Python 3.11 · FastAPI · Uvicorn · pdfplumber  
**AI:** Google Gemini 2.5 Flash · text-embedding-004 · Function Calling · SSE Streaming  
**Vector DB:** ChromaDB 0.5 · Cosine Similarity · Agentic Retrieval  
**Frontend:** React 18 · Vite · Tailwind CSS · Framer Motion · React Router  
**Infrastructure:** Docker Compose · Nginx · Multi-stage builds