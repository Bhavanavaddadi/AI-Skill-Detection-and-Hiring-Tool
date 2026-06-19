"""
Stack Overflow — free public API (300 req/day without key).
Top voted questions per skill tag reveal what practitioners actually need.
https://api.stackexchange.com/docs
"""
import httpx
from .base import BaseScraper, ScrapedItem
from .skills_vocab import extract_skills_from_text

TAGS = [
    "python", "machine-learning", "docker", "kubernetes", "react",
    "typescript", "devops", "data-science", "llm", "langchain",
    "tensorflow", "pytorch", "fastapi", "rust", "golang",
    "aws", "postgresql", "redis", "kafka", "spark",
]


class StackOverflowScraper(BaseScraper):
    name = "stackoverflow"
    _base = "https://api.stackexchange.com/2.3"

    async def scrape(self) -> list[ScrapedItem]:
        items = []
        async with httpx.AsyncClient(timeout=20) as client:
            for tag in TAGS:
                try:
                    r = await client.get(
                        f"{self._base}/questions",
                        params={
                            "tagged": tag,
                            "site": "stackoverflow",
                            "sort": "votes",
                            "order": "desc",
                            "pagesize": 20,
                        },
                    )
                    r.raise_for_status()
                    questions = r.json().get("items", [])
                except Exception as e:
                    print(f"[{self.name}] tag={tag}: {e}")
                    continue

                for q in questions:
                    title = q.get("title", "")
                    tags_str = " ".join(q.get("tags", []))
                    body = f"{title} {tags_str}"
                    skills = extract_skills_from_text(body)
                    if not skills:
                        continue
                    items.append(ScrapedItem(
                        source=self.name,
                        content_type="post",
                        title=title[:200],
                        body=body,
                        skills=skills,
                        url=q.get("link"),
                    ))

        print(f"[{self.name}] Scraped {len(items)} questions")
        return items
