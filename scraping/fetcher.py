from __future__ import annotations
import sys
import asyncio

if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

C:\Users\13038\Desktop\Claude Projects\competitive-intel-engine\scraping\crawler.py

from __future__ import annotations

import logging
from dataclasses import dataclass

from config.settings import get_settings
from scraping.cache import ScrapeCache
from scraping.crawler import Crawler

logger = logging.getLogger(__name__)


@dataclass
class RawPage:
    url: str
    html: str
    page_type: str


class Fetcher:
    """Fetches competitor web pages using Playwright.

    Handles JS-rendered pages, respects cache TTL, and uses
    the Crawler to discover key sub-pages.
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self.cache = ScrapeCache()
        self.crawler = Crawler()

    def fetch_page(self, url: str) -> str:
        """Fetch a single URL. Returns HTML string."""
        cached = self.cache.get(url)
        if cached is not None:
            return cached

        html = self._fetch_with_playwright(url)
        self.cache.set(url, html)
        return html

    def fetch_competitor(self, base_url: str) -> list[RawPage]:
        """Fetch all key pages for a single competitor.

        Discovers pricing, about, features, and blog pages
        from the base URL, then fetches each.
        """
        page_urls = self.crawler.discover_pages(base_url)
        pages: list[RawPage] = []

        for page_type, url in page_urls.items():
            try:
                html = self.fetch_page(url)
                pages.append(RawPage(url=url, html=html, page_type=page_type))
                logger.info("Fetched %s: %s", page_type, url)
            except Exception:
                logger.warning("Failed to fetch %s: %s", page_type, url, exc_info=True)

        return pages

    def _fetch_with_playwright(self, url: str) -> str:
        """Use Playwright to render and capture page HTML."""
        from playwright.sync_api import sync_playwright

        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url, timeout=self.settings.scrape_timeout_ms)
            page.wait_for_load_state("networkidle")
            html = page.content()
            browser.close()

        return html
