"""
Jobicy — free remote jobs API, no key needed.
https://jobicy.com/api/v2/remote-jobs
"""
import httpx
from .base import BaseScraper, ScrapedItem
from .skills_vocab import extract_skills_from_text


class JobicyScraper(BaseScraper):
    name = "jobicy"
    _url = "https://jobicy.com/api/v2/remote-jobs"

    async def scrape(self) -> list[ScrapedItem]:
        items = []
        async with httpx.AsyncClient(timeout=20) as client:
            for count in [50, 50]:  # two pages of 50
                try:
                    r = await client.get(self._url, params={"count": count, "geo": "anywhere"})
                    r.raise_for_status()
                    jobs = r.json().get("jobs", [])
                except Exception as e:
                    print(f"[{self.name}] Error: {e}")
                    break

                for job in jobs:
                    tags = " ".join(job.get("jobIndustry", []) + job.get("jobType", []))
                    body = f"{job.get('jobTitle', '')} {job.get('jobExcerpt', '')} {tags}"
                    skills = extract_skills_from_text(body)
                    if not skills:
                        continue
                    items.append(ScrapedItem(
                        source=self.name,
                        content_type="job",
                        title=job.get("jobTitle", ""),
                        body=body[:2000],
                        skills=skills,
                        role=job.get("jobTitle", ""),
                        url=job.get("url"),
                    ))

        print(f"[{self.name}] Scraped {len(items)} jobs")
        return items
