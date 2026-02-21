from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # API Keys
    anthropic_api_key: str

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Database
    database_url: str = "postgresql://user:pass@localhost:5432/intel_engine"

    # Scraping
    scrape_cache_ttl_hours: int = 24
    scrape_timeout_ms: int = 30000
    max_pages_per_competitor: int = 10

    # LLM
    llm_model: str = "claude-sonnet-4-5-20250929"
    llm_max_retries: int = 3
    llm_max_tokens: int = 4096

    # Logging
    log_level: str = "INFO"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
