"""
Reddit — public .json endpoint, no OAuth needed for hot/top posts.
Covers career and tech subreddits for skill trend signals.
"""
import asyncio
import httpx
from .base import BaseScraper, ScrapedItem
from .skills_vocab import extract_skills_from_text

SUBREDDITS = [
    "cscareerquestions",
    "datascience",
    "MachineLearning",
    "learnprogramming",
    "webdev",
    "devops",
    "programming",
    "artificial",
    "ExperiencedDevs",
]


class RedditScraper(BaseScraper):
    name = "reddit"

    async def scrape(self) -> list[ScrapedItem]:
        items = []
        headers = {"User-Agent": "skill-detection-tool/1.0 (research project)"}

        async with httpx.AsyncClient(timeout=20, headers=headers) as client:
            for sub in SUBREDDITS:
                try:
                    r = await client.get(
                        f"https://www.reddit.com/r/{sub}/hot.json",
                        params={"limit": 30},
                    )
                    r.raise_for_status()
                    posts = r.json()["data"]["children"]
                except Exception as e:
                    print(f"[{self.name}] r/{sub}: {e}")
                    await asyncio.sleep(1)
                    continue

                for p in posts:
                    d = p.get("data", {})
                    body = f"{d.get('title', '')} {d.get('selftext', '')}"
                    skills = extract_skills_from_text(body)
                    if not skills:
                        continue
                    items.append(ScrapedItem(
                        source=f"reddit/r/{sub}",
                        content_type="post",
                        title=d.get("title", "")[:200],
                        body=body[:2000],
                        skills=skills,
                        url=f"https://reddit.com{d.get('permalink', '')}",
                    ))

                # Polite delay between subreddits
                await asyncio.sleep(0.5)

        print(f"[{self.name}] Scraped {len(items)} posts")
        return items
