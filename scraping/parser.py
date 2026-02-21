from __future__ import annotations

import logging
from datetime import UTC, datetime

from bs4 import BeautifulSoup
from markdownify import markdownify as md

from api.schemas import CompetitorProfile, PageType, ScrapedPage
from scraping.fetcher import RawPage

logger = logging.getLogger(__name__)

# Maximum characters to keep per page to stay within LLM token limits.
MAX_CONTENT_LENGTH = 15_000


class Parser:
    """Converts raw HTML pages into structured CompetitorProfiles."""

    def build_profile(
        self, base_url: str, raw_pages: list[RawPage]
    ) -> CompetitorProfile:
        """Transform a list of raw pages into a normalized CompetitorProfile."""
        scraped: list[ScrapedPage] = []

        for raw in raw_pages:
            page = self._parse_page(raw)
            if page is not None:
                scraped.append(page)

        company_name = self._extract_company_name(raw_pages)

        return CompetitorProfile(
            company_name=company_name,
            url=base_url,
            pages_scraped=scraped,
            scraped_at=datetime.now(UTC),
        )

    def _parse_page(self, raw: RawPage) -> ScrapedPage | None:
        """Convert a single raw page to a ScrapedPage."""
        try:
            soup = BeautifulSoup(raw.html, "html.parser")

            # Remove noise: scripts, styles, nav, footer.
            for tag in soup(["script", "style", "nav", "footer", "header", "iframe"]):
                tag.decompose()

            # Extract metadata.
            meta = self._extract_meta(soup)

            # Convert to markdown and truncate.
            content = md(str(soup), strip=["img"])
            content = content.strip()
            if len(content) > MAX_CONTENT_LENGTH:
                content = content[:MAX_CONTENT_LENGTH] + "\n\n[...truncated]"

            page_type = PageType(raw.page_type)

            return ScrapedPage(
                page_type=page_type,
                url=raw.url,
                content_markdown=content,
                meta=meta,
            )

        except Exception:
            logger.warning("Failed to parse %s", raw.url, exc_info=True)
            return None

    @staticmethod
    def _extract_meta(soup: BeautifulSoup) -> dict:
        """Extract title, description, and Open Graph tags."""
        meta: dict = {}

        title_tag = soup.find("title")
        if title_tag:
            meta["title"] = title_tag.get_text(strip=True)

        desc = soup.find("meta", attrs={"name": "description"})
        if desc and desc.get("content"):
            meta["description"] = desc["content"]

        og_tags = {}
        for tag in soup.find_all("meta", attrs={"property": True}):
            prop = tag.get("property", "")
            if prop.startswith("og:"):
                og_tags[prop] = tag.get("content", "")
        if og_tags:
            meta["og_tags"] = og_tags

        return meta

    @staticmethod
    def _extract_company_name(raw_pages: list[RawPage]) -> str:
        """Best-effort extraction of company name from homepage title."""
        for page in raw_pages:
            if page.page_type == "homepage":
                soup = BeautifulSoup(page.html, "html.parser")
                title = soup.find("title")
                if title:
                    name = title.get_text(strip=True)
                    # Common patterns: "Company - Tagline" or "Company | Tagline"
                    for sep in [" - ", " | ", " — ", " : "]:
                        if sep in name:
                            return name.split(sep)[0].strip()
                    return name
        return "Unknown"
