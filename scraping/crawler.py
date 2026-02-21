from __future__ import annotations

import logging
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

from scraping.cache import ScrapeCache

logger = logging.getLogger(__name__)

# Common URL patterns for key page types.
PAGE_PATTERNS: dict[str, list[str]] = {
    "homepage": [""],
    "pricing": ["pricing", "plans", "packages"],
    "about": ["about", "about-us", "company", "team"],
    "features": ["features", "product", "solutions", "platform"],
    "blog": ["blog", "resources", "insights", "articles"],
}


class Crawler:
    """Discovers key sub-pages from a competitor's base URL.

    Strategy:
    1. Fetch the homepage.
    2. Extract all internal links.
    3. Match links against known patterns for pricing, about, etc.
    4. Return a dict of page_type -> URL.
    """

    def __init__(self) -> None:
        self.cache = ScrapeCache()

    def discover_pages(self, base_url: str) -> dict[str, str]:
        """Return a mapping of page_type -> URL for key pages."""
        base_url = base_url.rstrip("/")
        parsed_base = urlparse(base_url)
        discovered: dict[str, str] = {"homepage": base_url}

        # Fetch homepage to extract links.
        html = self.cache.get(base_url)
        if html is None:
            from scraping.fetcher import Fetcher

            fetcher = Fetcher()
            html = fetcher._fetch_with_playwright(base_url)
            self.cache.set(base_url, html)

        internal_links = self._extract_internal_links(html, parsed_base.netloc)

        # Match links against patterns.
        for page_type, patterns in PAGE_PATTERNS.items():
            if page_type == "homepage":
                continue
            for link in internal_links:
                path = urlparse(link).path.strip("/").lower()
                if any(path == p or path.startswith(p + "/") for p in patterns):
                    discovered[page_type] = link
                    break

        # Fallback: construct candidate URLs for missing page types.
        for page_type, patterns in PAGE_PATTERNS.items():
            if page_type not in discovered:
                candidate = f"{base_url}/{patterns[0]}"
                discovered[page_type] = candidate
                logger.debug("Fallback URL for %s: %s", page_type, candidate)

        logger.info(
            "Discovered %d pages for %s: %s",
            len(discovered),
            base_url,
            list(discovered.keys()),
        )
        return discovered

    @staticmethod
    def _extract_internal_links(html: str, domain: str) -> list[str]:
        """Extract all internal links from HTML."""
        soup = BeautifulSoup(html, "html.parser")
        links: list[str] = []

        for anchor in soup.find_all("a", href=True):
            href: str = anchor["href"]
            parsed = urlparse(href)

            # Relative link.
            if not parsed.netloc:
                links.append(urljoin(f"https://{domain}", href))
            # Same-domain link.
            elif parsed.netloc == domain:
                links.append(href)

        return list(set(links))
