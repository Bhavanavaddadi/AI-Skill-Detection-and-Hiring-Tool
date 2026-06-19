from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


@dataclass
class ScrapedItem:
    source: str
    content_type: str  # "job", "blog", "post", "comment", "repo"
    title: str
    body: str
    skills: list = field(default_factory=list)
    role: Optional[str] = None
    url: Optional[str] = None
    scraped_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class BaseScraper(ABC):
    name: str = "base"

    @abstractmethod
    async def scrape(self) -> list[ScrapedItem]:
        raise NotImplementedError
