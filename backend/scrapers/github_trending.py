"""
GitHub Trending — scraped with BeautifulSoup (no official API).
Trending repos are the best real-time signal for what technologies are hot.
"""
import httpx
from bs4 import BeautifulSoup
from .base import BaseScraper, ScrapedItem
from .skills_vocab import extract_skills_from_text

LANGUAGES = ["", "python", "javascript", "typescript", "go", "rust", "java", "kotlin"]


class GitHubTrendingScraper(BaseScraper):
    name = "github_trending"

    async def scrape(self) -> list[ScrapedItem]:
        items = []
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        }

        async with httpx.AsyncClient(timeout=20, headers=headers, follow_redirects=True) as client:
            for lang in LANGUAGES:
                url = "https://github.com/trending"
                params = {"since": "weekly"}
                if lang:
                    url += f"/{lang}"
                try:
                    r = await client.get(url, params=params)
                    r.raise_for_status()
                except Exception as e:
                    print(f"[{self.name}] lang={lang or 'all'}: {e}")
                    continue

                soup = BeautifulSoup(r.text, "html.parser")
                repos = soup.select("article.Box-row")

                for repo in repos[:25]:
                    name_el = repo.select_one("h2 a")
                    desc_el = repo.select_one("p")
                    lang_el = repo.select_one("[itemprop='programmingLanguage']")

                    name = name_el.get_text(strip=True).replace("\n", "").replace(" ", "") if name_el else ""
                    desc = desc_el.get_text(strip=True) if desc_el else ""
                    repo_lang = lang_el.get_text(strip=True) if lang_el else ""

                    body = f"{name} {desc} {repo_lang}"
                    skills = extract_skills_from_text(body)

                    # Always include the repo language as a skill signal
                    if repo_lang and repo_lang not in skills:
                        skills.append(repo_lang)

                    if not skills:
                        continue

                    href = name_el.get("href", "") if name_el else ""
                    items.append(ScrapedItem(
                        source=self.name,
                        content_type="repo",
                        title=name,
                        body=body[:500],
                        skills=skills,
                        url=f"https://github.com{href}" if href else None,
                    ))

        print(f"[{self.name}] Scraped {len(items)} trending repos")
        return items
