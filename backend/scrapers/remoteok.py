"""
RemoteOK — free JSON API, no key required.
https://remoteok.com/api
"""
import httpx
from .base import BaseScraper, ScrapedItem
from .skills_vocab import extract_skills_from_text


class RemoteOKScraper(BaseScraper):
    name = "remoteok"
    _url = "https://remoteok.com/api"

    async def scrape(self) -> list[ScrapedItem]:
        items = []
        async with httpx.AsyncClient(
            timeout=20,
            headers={"User-Agent": "Mozilla/5.0 (compatible; skill-tool/1.0)"},
        ) as client:
            try:
                r = await client.get(self._url)
                r.raise_for_status()
                data = r.json()
            except Exception as e:
                print(f"[{self.name}] Error: {e}")
                return []

        for job in data[1:][:80]:  # first element is metadata
            if not isinstance(job, dict):
                continue
            tags = " ".join(job.get("tags", []))
            body = f"{job.get('position', '')} {job.get('description', '')} {tags}"
            skills = extract_skills_from_text(body)
            if not skills:
                continue
            items.append(ScrapedItem(
                source=self.name,
                content_type="job",
                title=job.get("position", ""),
                body=body[:2000],
                skills=skills,
                role=job.get("position", ""),
                url=job.get("url"),
            ))

        print(f"[{self.name}] Scraped {len(items)} jobs")
        return items
