"""
Orchestrator — runs all 7 scrapers in parallel with asyncio.gather,
then seeds ChromaDB (roles + market signals) and rebuilds the knowledge graph.
"""
import asyncio
from datetime import datetime, timezone

import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

from config import settings
from .arbeitnow import ArbeitnowScraper
from .remoteok import RemoteOKScraper
from .hackernews import HackerNewsScraper
from .reddit import RedditScraper
from .devto import DevToScraper
from .github_trending import GitHubTrendingScraper
from .stackoverflow import StackOverflowScraper
from .jobicy import JobicyScraper
from .weworkremotely import WeWorkRemotelyScraper
from .himalayas import HimalayadScraper
from .web_search import WebSearchScraper
from .base import ScrapedItem

_ef = DefaultEmbeddingFunction()

_ALL_SCRAPERS = [
    # Job boards — structured APIs
    ArbeitnowScraper(),
    RemoteOKScraper(),
    JobicyScraper(),
    WeWorkRemotelyScraper(),
    HimalayadScraper(),
    # Community / trend signals
    HackerNewsScraper(),
    RedditScraper(),
    DevToScraper(),
    GitHubTrendingScraper(),
    StackOverflowScraper(),
    # Open internet — DuckDuckGo discovers random job pages across the web
    WebSearchScraper(),
]

# Shared state (module-level, single process)
_state: dict = {
    "running": False,
    "last_run": None,
    "last_counts": {},
    "total_items": 0,
    "graph_stats": {},
}


async def run_all_scrapers() -> dict:
    """
    Run all scrapers concurrently, then:
      1. Upsert scraped job roles into ChromaDB (replaces/augments hardcoded 42)
      2. Upsert all content into market_signals collection
      3. Build and save the knowledge graph
    """
    if _state["running"]:
        return {"status": "already_running"}

    _state["running"] = True
    try:
        print("=== Scraper Orchestrator: starting parallel run ===")
        results = await asyncio.gather(
            *[s.scrape() for s in _ALL_SCRAPERS],
            return_exceptions=True,
        )

        all_items: list[ScrapedItem] = []
        counts: dict[str, int] = {}
        for scraper, result in zip(_ALL_SCRAPERS, results):
            if isinstance(result, Exception):
                print(f"[orchestrator] {scraper.name} failed: {result}")
                counts[scraper.name] = 0
            else:
                counts[scraper.name] = len(result)
                all_items.extend(result)

        print(f"=== Total scraped: {len(all_items)} items across {len(_ALL_SCRAPERS)} sources ===")

        job_items = [i for i in all_items if i.content_type == "job" and i.role]
        roles_seeded = _seed_job_roles(job_items)
        signals_seeded = _seed_market_signals(all_items)

        from services.knowledge_graph import KnowledgeGraph
        kg = KnowledgeGraph.load()   # load existing accumulated graph
        kg.build_from_items(all_items)
        kg.trim(max_skill_nodes=600)  # evict lowest-signal nodes if overloaded
        kg.save()
        graph_stats = kg.stats()

        _state["last_run"] = datetime.now(timezone.utc).isoformat()
        _state["last_counts"] = counts
        _state["total_items"] = len(all_items)
        _state["graph_stats"] = graph_stats

        summary = {
            "status": "completed",
            "total_items": len(all_items),
            "roles_seeded_to_chromadb": roles_seeded,
            "market_signals_seeded": signals_seeded,
            "counts_by_source": counts,
            "graph": graph_stats,
        }
        print(f"=== Scrape complete: {summary} ===")
        return summary

    finally:
        _state["running"] = False


def _seed_job_roles(job_items: list[ScrapedItem]) -> int:
    """
    Aggregate scraped job postings by role, merge their skills,
    then upsert into ChromaDB (same collection as the 42 hardcoded roles).
    """
    if not job_items:
        return 0

    try:
        client = chromadb.HttpClient(host=settings.chroma_host, port=settings.chroma_port)
        collection = client.get_or_create_collection(
            name=settings.chroma_collection,
            embedding_function=_ef,
            metadata={"hnsw:space": "cosine"},
        )
    except Exception as e:
        print(f"[orchestrator] ChromaDB connection failed: {e}")
        return 0

    # Group by normalized role name → union of skills
    role_skills: dict[str, set] = {}
    for item in job_items:
        role = item.role.strip()
        if not role:
            continue
        role_skills.setdefault(role, set()).update(item.skills)

    ids, documents, metadatas = [], [], []
    for idx, (role, skills) in enumerate(role_skills.items()):
        skills_str = ", ".join(sorted(skills))
        ids.append(f"live_role_{idx}")
        documents.append(f"{role}: {skills_str}")
        metadatas.append({"role": role, "skills": skills_str, "source": "live_scraped"})

    if ids:
        collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
        print(f"[orchestrator] Upserted {len(ids)} live roles into ChromaDB")

    return len(ids)


_MAX_SIGNALS = 3000  # evict oldest batch when exceeded

def _seed_market_signals(all_items: list[ScrapedItem]) -> int:
    """
    Append scraped items into market_signals collection using timestamped IDs
    so data accumulates across scrapes. Evicts the oldest batch when > _MAX_SIGNALS.
    """
    if not all_items:
        return 0

    try:
        client = chromadb.HttpClient(host=settings.chroma_host, port=settings.chroma_port)
        collection = client.get_or_create_collection(
            name="market_signals",
            embedding_function=_ef,
            metadata={"hnsw:space": "cosine"},
        )
    except Exception as e:
        print(f"[orchestrator] ChromaDB connection failed for signals: {e}")
        return 0

    # Evict oldest entries if we'd exceed _MAX_SIGNALS
    try:
        existing_count = collection.count()
        if existing_count + len(all_items) > _MAX_SIGNALS:
            overage = existing_count + len(all_items) - _MAX_SIGNALS
            oldest = collection.get(limit=overage, include=[])
            if oldest["ids"]:
                collection.delete(ids=oldest["ids"])
                print(f"[orchestrator] Evicted {len(oldest['ids'])} old signals to stay under limit")
    except Exception as e:
        print(f"[orchestrator] Eviction check failed (non-fatal): {e}")

    # Use epoch-based IDs so new batches don't overwrite previous ones
    import time
    batch_ts = int(time.time())
    ids, documents, metadatas = [], [], []
    for idx, item in enumerate(all_items):
        skill_str = ", ".join(item.skills)
        ids.append(f"signal_{batch_ts}_{idx}")
        documents.append(f"{item.title}: {skill_str}")
        metadatas.append({
            "source": item.source,
            "content_type": item.content_type,
            "title": item.title[:200],
            "url": item.url or "",
            "skills": skill_str,
            "scraped_at": item.scraped_at,
            "batch_ts": str(batch_ts),
        })

    collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
    print(f"[orchestrator] Upserted {len(ids)} market signals (batch {batch_ts})")
    return len(ids)


def get_status() -> dict:
    return {
        "running": _state["running"],
        "last_run": _state["last_run"],
        "last_counts": _state["last_counts"],
        "total_items": _state["total_items"],
        "graph_stats": _state["graph_stats"],
        "scrapers": [s.name for s in _ALL_SCRAPERS],
    }
