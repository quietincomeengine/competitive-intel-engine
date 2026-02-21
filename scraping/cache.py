from __future__ import annotations

import hashlib
import json
import logging
from datetime import UTC, datetime, timedelta
from typing import Optional

from config.settings import get_settings

logger = logging.getLogger(__name__)

# In-memory cache for development. Replace with Redis for production.
_cache: dict[str, dict] = {}


class ScrapeCache:
    """Caches raw scrape results to avoid redundant fetches.

    Uses an in-memory dict for development. Swap the backing store
    to Redis for production (set/get with TTL).
    """

    def __init__(self) -> None:
        self.ttl_hours = get_settings().scrape_cache_ttl_hours

    @staticmethod
    def _key(url: str) -> str:
        return hashlib.sha256(url.encode()).hexdigest()

    def get(self, url: str) -> Optional[str]:
        """Return cached HTML if present and not expired."""
        key = self._key(url)
        entry = _cache.get(key)
        if entry is None:
            return None

        expires_at = entry["cached_at"] + timedelta(hours=self.ttl_hours)
        if datetime.now(UTC) > expires_at:
            del _cache[key]
            logger.debug("Cache expired for %s", url)
            return None

        logger.debug("Cache hit for %s", url)
        return entry["html"]

    def set(self, url: str, html: str) -> None:
        """Store HTML content in cache."""
        key = self._key(url)
        _cache[key] = {"html": html, "cached_at": datetime.now(UTC)}
        logger.debug("Cached %s (%d bytes)", url, len(html))

    def invalidate(self, url: str) -> None:
        """Remove a URL from cache."""
        key = self._key(url)
        _cache.pop(key, None)

    def clear(self) -> None:
        """Clear the entire cache."""
        _cache.clear()
