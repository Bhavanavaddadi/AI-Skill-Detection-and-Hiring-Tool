"""
Web Search Scraper — uses DuckDuckGo to discover real job postings across the internet.

Flow:
  1. Search DuckDuckGo with job-related queries (free, no key)
  2. Collect result snippets + URLs
  3. For URLs matching known ATS/job board patterns, fetch the full page
  4. Extract skills from all text found
"""
import asyncio
import re

import httpx
from bs4 import BeautifulSoup

from .base import BaseScraper, ScrapedItem
from .skills_vocab import extract_skills_from_text

# Queries that surface real job postings across the web
_SEARCH_QUERIES = [
    "python developer job requirements skills hiring 2024",
    "machine learning engineer job description must have skills",
    "software engineer job posting kubernetes docker required",
    "data scientist hiring qualifications requirements",
    "devops engineer job description skills required",
    "react typescript frontend developer job posting",
    "backend engineer golang rust job requirements",
    "AI LLM engineer hiring skills required",
    "data engineer spark kafka airflow job posting",
    "full stack engineer job description requirements",
    "cloud architect AWS GCP job requirements hiring",
    "cybersecurity engineer job posting requirements skills",
    "mobile developer ios android job requirements",
    "MLOps engineer job description requirements",
    "generative AI engineer LangChain job posting",
]

# URL patterns that indicate a real job posting page (worth fetching fully)
_JOB_PAGE_PATTERNS = [
    r"greenhouse\.io",
    r"lever\.co",
    r"workable\.com",
    r"ashbyhq\.com",
    r"breezy\.hr",
    r"jobs\.lever\.co",
    r"boards\.greenhouse\.io",
    r"apply\.workable\.com",
    r"jobs\.smartrecruiters\.com",
    r"careers\.",
    r"/jobs/",
    r"/careers/",
    r"job-board",
    r"job_posting",
]
_JOB_URL_RE = re.compile("|".join(_JOB_PAGE_PATTERNS), re.IGNORECASE)

# Tags to strip when extracting text from job pages
_STRIP_TAGS = ["script", "style", "nav", "footer", "header", "aside"]


def _is_job_page(url: str) -> bool:
    return bool(_JOB_URL_RE.search(url or ""))


def _extract_text_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(_STRIP_TAGS):
        tag.decompose()
    return soup.get_text(separator=" ", strip=True)[:3000]


class WebSearchScraper(BaseScraper):
    name = "web_search"

    async def scrape(self) -> list[ScrapedItem]:
        items: list[ScrapedItem] = []

        # DuckDuckGo search — collect snippets and URLs
        search_results: list[dict] = []
        try:
            from duckduckgo_search import DDGS
            with DDGS() as ddgs:
                for query in _SEARCH_QUERIES:
                    try:
                        hits = list(ddgs.text(query, max_results=8))
                        search_results.extend(hits)
                    except Exception as e:
                        print(f"[{self.name}] DDG query '{query[:40]}': {e}")
                    await asyncio.sleep(0.3)  # polite pacing
        except ImportError:
            print(f"[{self.name}] duckduckgo-search not installed, skipping web search")
            return []
        except Exception as e:
            print(f"[{self.name}] DuckDuckGo error: {e}")
            return []

        # Deduplicate by URL
        seen_urls: set[str] = set()
        unique_results: list[dict] = []
        for r in search_results:
            url = r.get("href", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_results.append(r)

        # Step 1: Extract skills from snippets immediately (fast, no fetching)
        for r in unique_results:
            snippet = f"{r.get('title', '')} {r.get('body', '')}"
            skills = extract_skills_from_text(snippet)
            if skills:
                items.append(ScrapedItem(
                    source=f"{self.name}/snippet",
                    content_type="job",
                    title=r.get("title", "")[:200],
                    body=snippet[:2000],
                    skills=skills,
                    role=_infer_role_from_title(r.get("title", "")),
                    url=r.get("href"),
                ))

        # Step 2: Fetch full pages for known ATS/job board URLs (richer data)
        job_urls = [r for r in unique_results if _is_job_page(r.get("href", ""))][:15]
        if job_urls:
            fetched = await _fetch_pages_parallel(job_urls)
            for r, page_text in zip(job_urls, fetched):
                if not page_text:
                    continue
                skills = extract_skills_from_text(page_text)
                if len(skills) < 2:
                    continue
                # Merge with the snippet item if it exists, else add new
                url = r.get("href", "")
                existing = next((i for i in items if i.url == url), None)
                if existing:
                    existing.skills = list(set(existing.skills + skills))
                    existing.body = page_text[:2000]
                else:
                    items.append(ScrapedItem(
                        source=f"{self.name}/full_page",
                        content_type="job",
                        title=r.get("title", "")[:200],
                        body=page_text[:2000],
                        skills=skills,
                        role=_infer_role_from_title(r.get("title", "")),
                        url=url,
                    ))

        print(f"[{self.name}] Scraped {len(items)} items ({len(job_urls)} full pages fetched)")
        return items


def _infer_role_from_title(title: str) -> str:
    """Best-effort role extraction from a page/result title."""
    if not title:
        return ""
    # Strip common suffixes like "at Acme", "| Company", "- Apply Now"
    role = re.split(r"\s+at\s+|\s*[|\-–]\s*|\s+@\s+", title)[0].strip()
    return role[:100]


async def _fetch_pages_parallel(results: list[dict]) -> list[str]:
    """Fetch multiple job pages concurrently. Returns text or empty string on failure."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }
    async with httpx.AsyncClient(timeout=12, headers=headers, follow_redirects=True) as client:
        tasks = [_safe_fetch(client, r.get("href", "")) for r in results]
        return list(await asyncio.gather(*tasks))


async def _safe_fetch(client: httpx.AsyncClient, url: str) -> str:
    if not url:
        return ""
    try:
        r = await client.get(url)
        if r.status_code == 200 and "text/html" in r.headers.get("content-type", ""):
            return _extract_text_from_html(r.text)
    except Exception:
        pass
    return ""
