from scraping.fetcher import RawPage
from scraping.parser import Parser


class TestParser:
    def test_build_profile_extracts_company_name(self, sample_html: str):
        raw_pages = [
            RawPage(url="https://testco.example.com", html=sample_html, page_type="homepage")
        ]
        parser = Parser()
        profile = parser.build_profile("https://testco.example.com", raw_pages)

        assert profile.company_name == "TestCo"

    def test_build_profile_strips_noise_tags(self, sample_html: str):
        raw_pages = [
            RawPage(url="https://testco.example.com", html=sample_html, page_type="homepage")
        ]
        parser = Parser()
        profile = parser.build_profile("https://testco.example.com", raw_pages)

        page = profile.pages_scraped[0]
        # nav and footer should be stripped
        assert "Copyright" not in page.content_markdown
        # main content should remain
        assert "all-in-one" in page.content_markdown

    def test_build_profile_extracts_meta(self, sample_html: str):
        raw_pages = [
            RawPage(url="https://testco.example.com", html=sample_html, page_type="homepage")
        ]
        parser = Parser()
        profile = parser.build_profile("https://testco.example.com", raw_pages)

        meta = profile.pages_scraped[0].meta
        assert meta["title"] == "TestCo - All-in-One Platform"
        assert "description" in meta
        assert "og_tags" in meta

    def test_build_profile_handles_empty_pages(self):
        raw_pages = [
            RawPage(url="https://testco.example.com", html="<html></html>", page_type="homepage")
        ]
        parser = Parser()
        profile = parser.build_profile("https://testco.example.com", raw_pages)

        assert profile.company_name == "Unknown"
