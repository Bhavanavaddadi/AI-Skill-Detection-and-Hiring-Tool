"""
Himalayas — free remote jobs API, no key needed.
https://himalayas.app/jobs/api
"""
import httpx
from .base import BaseScraper, ScrapedItem
from .skills_vocab import extract_skills_from_text


class HimalayadScraper(BaseScraper):
    name = "himalayas"
    _url = "https://himalayas.app/jobs/api"

    async def scrape(self) -> list[ScrapedItem]:
        items = []
        async with httpx.AsyncClient(timeout=20) as client:
            try:
                r = await client.get(self._url, params={"limit": 100})
                r.raise_for_status()
                jobs = r.json().get("jobs", [])
            except Exception as e:
                print(f"[{self.name}] Error: {e}")
                return []

        for job in jobs:
            tech_stack = " ".join(job.get("techStack", []))
            body = f"{job.get('title', '')} {job.get('description', '')} {tech_stack}"
            skills = extract_skills_from_text(body)

            # Tech stack tags are direct skill signals — add them even if not in vocab
            for tech in job.get("techStack", []):
                if tech and tech not in skills:
                    skills.append(tech)

            if not skills:
                continue

            items.append(ScrapedItem(
                source=self.name,
                content_type="job",
                title=job.get("title", ""),
                body=body[:2000],
                skills=skills,
                role=job.get("title", ""),
                url=job.get("applicationLink") or job.get("url"),
            ))

        print(f"[{self.name}] Scraped {len(items)} jobs")
        return items
