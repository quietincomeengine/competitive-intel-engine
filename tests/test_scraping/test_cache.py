from scraping.cache import ScrapeCache


class TestScrapeCache:
    def setup_method(self):
        self.cache = ScrapeCache()
        self.cache.clear()

    def test_set_and_get(self):
        self.cache.set("https://example.com", "<html>test</html>")
        result = self.cache.get("https://example.com")
        assert result == "<html>test</html>"

    def test_get_returns_none_for_missing(self):
        result = self.cache.get("https://nonexistent.com")
        assert result is None

    def test_invalidate(self):
        self.cache.set("https://example.com", "<html>test</html>")
        self.cache.invalidate("https://example.com")
        assert self.cache.get("https://example.com") is None

    def test_clear(self):
        self.cache.set("https://a.com", "a")
        self.cache.set("https://b.com", "b")
        self.cache.clear()
        assert self.cache.get("https://a.com") is None
        assert self.cache.get("https://b.com") is None
