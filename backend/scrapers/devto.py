"""
Dev.to — public article API, no key needed.
Tech blogs are a strong signal for emerging and trending skills.
https://developers.forem.com/api
"""
import httpx
from .base import BaseScraper, ScrapedItem
from .skills_vocab import extract_skills_from_text

TAGS = [
    "python", "javascript", "typescript", "machinelearning", "ai",
    "devops", "career", "webdev", "datascience", "rust", "go",
    "docker", "kubernetes", "llm", "react", "backend",
]


class DevToScraper(BaseScraper):
    name = "devto"

    async def scrape(self) -> list[ScrapedItem]:
        items = []
        async with httpx.AsyncClient(timeout=20) as client:
            for tag in TAGS:
                try:
                    r = await client.get(
                        "https://dev.to/api/articles",
                        params={"tag": tag, "per_page": 20, "top": 1},
                    )
                    r.raise_for_status()
                    articles = r.json()
                except Exception as e:
                    print(f"[{self.name}] tag={tag}: {e}")
                    continue

                for article in articles:
                    tag_list = " ".join(article.get("tag_list", []))
                    body = f"{article.get('title', '')} {article.get('description', '')} {tag_list}"
                    skills = extract_skills_from_text(body)
                    if not skills:
                        continue
                    items.append(ScrapedItem(
                        source=self.name,
                        content_type="blog",
                        title=article.get("title", "")[:200],
                        body=body[:2000],
                        skills=skills,
                        url=article.get("url"),
                    ))

        print(f"[{self.name}] Scraped {len(items)} articles")
        return items
