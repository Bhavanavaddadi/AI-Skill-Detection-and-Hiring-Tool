"""
We Work Remotely — RSS feed scraping, no key needed.
Covers programming, DevOps, design, and product categories.
"""
import asyncio
import xml.etree.ElementTree as ET

import httpx
from .base import BaseScraper, ScrapedItem
from .skills_vocab import extract_skills_from_text

_RSS_FEEDS = [
    ("https://weworkremotely.com/categories/remote-programming-jobs.rss", "programming"),
    ("https://weworkremotely.com/categories/remote-devops-sysadmin-jobs.rss", "devops"),
    ("https://weworkremotely.com/categories/remote-back-end-programming-jobs.rss", "backend"),
    ("https://weworkremotely.com/categories/remote-front-end-programming-jobs.rss", "frontend"),
    ("https://weworkremotely.com/categories/remote-full-stack-programming-jobs.rss", "fullstack"),
    ("https://weworkremotely.com/categories/remote-data-science-jobs.rss", "data"),
]


class WeWorkRemotelyScraper(BaseScraper):
    name = "weworkremotely"

    async def scrape(self) -> list[ScrapedItem]:
        items = []
        headers = {"User-Agent": "Mozilla/5.0 (compatible; skill-tool/1.0)"}

        async with httpx.AsyncClient(timeout=20, headers=headers) as client:
            for feed_url, category in _RSS_FEEDS:
                try:
                    r = await client.get(feed_url)
                    r.raise_for_status()
                    root = ET.fromstring(r.text)
                except Exception as e:
                    print(f"[{self.name}] {category}: {e}")
                    await asyncio.sleep(0.5)
                    continue

                for item_el in root.findall(".//item")[:30]:
                    title = item_el.findtext("title") or ""
                    description = item_el.findtext("description") or ""
                    link = item_el.findtext("link") or ""

                    # Strip HTML tags from description
                    clean_desc = ET.fromstring(f"<r>{description}</r>").itertext() if description else []
                    desc_text = " ".join(clean_desc) if not isinstance(clean_desc, str) else clean_desc

                    body = f"{title} {desc_text}"
                    skills = extract_skills_from_text(body)
                    if not skills:
                        continue

                    items.append(ScrapedItem(
                        source=self.name,
                        content_type="job",
                        title=title[:200],
                        body=body[:2000],
                        skills=skills,
                        role=title.split(" at ")[0].split(" - ")[0].strip(),
                        url=link,
                    ))

                await asyncio.sleep(0.3)

        print(f"[{self.name}] Scraped {len(items)} jobs")
        return items
