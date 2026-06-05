from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "AI Lead Discovery Platform"
    debug: bool = True

    database_url: str = "postgresql+asyncpg://localhost:5432/lead_generate"
    database_url_sync: str = "postgresql://localhost:5432/lead_generate"

    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/0"

    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:3b"

    google_places_api_key: str = ""

    vibe_prospecting_api_url: str = "https://api.explorium.ai"

    playwright_headless: bool = True
    scrape_delay_seconds: int = 3
    max_leads_per_search: int = 100

    cors_origins: list[str] = ["http://localhost:3000"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
