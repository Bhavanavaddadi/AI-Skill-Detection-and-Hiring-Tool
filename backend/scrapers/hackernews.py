"""
Hacker News — Algolia search API, free, no key.
Targets: Who's Hiring posts, job stories, tech discussion comments.
https://hn.algolia.com/api
"""
import httpx
from .base import BaseScraper, ScrapedItem
from .skills_vocab import extract_skills_from_text

_STORY_QUERIES = [
    "who is hiring",
    "hiring software engineer remote",
    "machine learning engineer job",
    "full stack developer remote",
]

_COMMENT_QUERIES = [
    "python machine learning hiring remote",
    "react node typescript engineer",
    "devops kubernetes docker",
    "data engineer spark kafka",
]


class HackerNewsScraper(BaseScraper):
    name = "hackernews"
    _base = "https://hn.algolia.com/api/v1"

    async def scrape(self) -> list[ScrapedItem]:
        items = []
        async with httpx.AsyncClient(timeout=20) as client:
            # Job stories
            for query in _STORY_QUERIES:
                try:
                    r = await client.get(
                        f"{self._base}/search",
                        params={"query": query, "tags": "story", "hitsPerPage": 25},
                    )
                    r.raise_for_status()
                    for hit in r.json().get("hits", []):
                        body = f"{hit.get('title', '')} {hit.get('story_text') or ''}"
                        skills = extract_skills_from_text(body)
                        if not skills:
                            continue
                        items.append(ScrapedItem(
                            source=self.name,
                            content_type="post",
                            title=hit.get("title", ""),
                            body=body[:2000],
                            skills=skills,
                            url=f"https://news.ycombinator.com/item?id={hit.get('objectID')}",
                        ))
                except Exception as e:
                    print(f"[{self.name}] story query '{query}': {e}")

            # Hiring comments (rich in skill mentions)
            for query in _COMMENT_QUERIES:
                try:
                    r = await client.get(
                        f"{self._base}/search",
                        params={"query": query, "tags": "comment", "hitsPerPage": 40},
                    )
                    r.raise_for_status()
                    for hit in r.json().get("hits", []):
                        body = hit.get("comment_text") or ""
                        if len(body) < 60:
                            continue
                        skills = extract_skills_from_text(body)
                        if len(skills) < 2:
                            continue
                        items.append(ScrapedItem(
                            source=self.name,
                            content_type="comment",
                            title=f"HN comment {hit.get('objectID', '')}",
                            body=body[:2000],
                            skills=skills,
                        ))
                except Exception as e:
                    print(f"[{self.name}] comment query '{query}': {e}")

        print(f"[{self.name}] Scraped {len(items)} items")
        return items
