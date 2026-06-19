"""
Arbeitnow job board — free REST API, no key required.
https://www.arbeitnow.com/api/job-board-api
"""
import httpx
from .base import BaseScraper, ScrapedItem
from .skills_vocab import extract_skills_from_text


class ArbeitnowScraper(BaseScraper):
    name = "arbeitnow"
    _url = "https://www.arbeitnow.com/api/job-board-api"

    async def scrape(self) -> list[ScrapedItem]:
        items = []
        async with httpx.AsyncClient(timeout=20) as client:
            try:
                r = await client.get(self._url)
                r.raise_for_status()
                data = r.json()
            except Exception as e:
                print(f"[{self.name}] Error: {e}")
                return []

        for job in data.get("data", [])[:80]:
            body = f"{job.get('title', '')} {job.get('description', '')}"
            skills = extract_skills_from_text(body)
            if not skills:
                continue
            # Strip company from title (e.g. "Engineer at Acme" → "Engineer")
            raw_title = job.get("title", "")
            role = raw_title.split(" at ")[0].split(" @")[0].strip()
            items.append(ScrapedItem(
                source=self.name,
                content_type="job",
                title=raw_title,
                body=body[:2000],
                skills=skills,
                role=role,
                url=job.get("url"),
            ))

        print(f"[{self.name}] Scraped {len(items)} jobs")
        return items
