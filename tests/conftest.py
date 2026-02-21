import os
from datetime import datetime

import pytest

from api.schemas import CompetitorProfile, PageType, ScrapedPage

# Set a dummy API key for tests that don't hit the real API.
os.environ.setdefault("ANTHROPIC_API_KEY", "sk-ant-test-key")


@pytest.fixture
def sample_profile() -> CompetitorProfile:
    """A minimal CompetitorProfile for unit tests."""
    return CompetitorProfile(
        company_name="TestCo",
        url="https://testco.example.com",
        pages_scraped=[
            ScrapedPage(
                page_type=PageType.HOMEPAGE,
                url="https://testco.example.com",
                content_markdown="# TestCo\n\nThe all-in-one platform for teams.",
                meta={"title": "TestCo - All-in-One Platform"},
            ),
            ScrapedPage(
                page_type=PageType.PRICING,
                url="https://testco.example.com/pricing",
                content_markdown="## Pricing\n\n- Free: $0\n- Pro: $29/mo\n- Enterprise: Contact us",
                meta={"title": "Pricing - TestCo"},
            ),
            ScrapedPage(
                page_type=PageType.ABOUT,
                url="https://testco.example.com/about",
                content_markdown="## About\n\nFounded in 2020. 50 employees.",
                meta={"title": "About - TestCo"},
            ),
        ],
        scraped_at=datetime(2025, 1, 1),
    )


@pytest.fixture
def sample_html() -> str:
    """Minimal HTML page for scraping tests."""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>TestCo - All-in-One Platform</title>
        <meta name="description" content="The best platform for teams.">
        <meta property="og:title" content="TestCo">
    </head>
    <body>
        <nav><a href="/pricing">Pricing</a><a href="/about">About</a></nav>
        <main>
            <h1>The all-in-one platform for teams</h1>
            <p>Start your free trial today.</p>
            <a href="/signup">Get Started</a>
        </main>
        <footer>Copyright 2025</footer>
    </body>
    </html>
    """
