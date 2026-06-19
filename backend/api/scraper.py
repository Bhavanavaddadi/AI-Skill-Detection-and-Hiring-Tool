from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel
from typing import List

from scrapers.orchestrator import run_all_scrapers, get_status
from services.knowledge_graph import KnowledgeGraph

router = APIRouter()


# ── Scraper control ──────────────────────────────────────────────────────────

@router.post("/run")
async def trigger_scrape(background_tasks: BackgroundTasks):
    """
    Kick off a full parallel scrape of all 7 sources in the background.
    Returns immediately — poll /api/scraper/status to track progress.
    """
    status = get_status()
    if status["running"]:
        raise HTTPException(status_code=409, detail="A scrape is already in progress.")
    background_tasks.add_task(run_all_scrapers)
    return {
        "message": "Scrape started. All 7 sources running in parallel.",
        "sources": status["scrapers"],
        "poll": "/api/scraper/status",
    }


@router.get("/status")
async def scrape_status():
    """Return current scraper state and last run summary."""
    return get_status()


# ── Knowledge Graph ──────────────────────────────────────────────────────────

@router.get("/graph/stats")
async def graph_stats():
    """
    High-level graph analytics: top skills, top co-occurring pairs,
    trending skills in community vs. job market.
    """
    kg = KnowledgeGraph.load()
    if kg.G.number_of_nodes() == 0:
        raise HTTPException(
            status_code=404,
            detail="Knowledge graph is empty. Run POST /api/scraper/run first.",
        )
    return kg.stats()


@router.get("/graph/export")
async def graph_export():
    """
    Export full graph as D3.js-compatible node-link JSON for visualization.
    Returns top 120 skill nodes + all role nodes with edges.
    """
    kg = KnowledgeGraph.load()
    if kg.G.number_of_nodes() == 0:
        raise HTTPException(
            status_code=404,
            detail="Knowledge graph is empty. Run POST /api/scraper/run first.",
        )
    return kg.export_for_viz()


@router.get("/graph/skill/{skill_name}")
async def skill_detail(skill_name: str):
    """
    Return all connections for a specific skill — what roles require it,
    what other skills it co-occurs with, and its mention breakdown by source.
    """
    kg = KnowledgeGraph.load()
    result = kg.skill_neighbors(skill_name)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


class GapRequest(BaseModel):
    skills: List[str]
    role: str = ""


@router.post("/graph/gap")
async def gap_analysis(req: GapRequest):
    """
    Given a candidate's skill list, return what they're missing
    compared to a target role (or the overall market top-30).
    """
    kg = KnowledgeGraph.load()
    if kg.G.number_of_nodes() == 0:
        raise HTTPException(
            status_code=404,
            detail="Knowledge graph is empty. Run POST /api/scraper/run first.",
        )
    return kg.gap_analysis(req.skills, role_name=req.role or None)
