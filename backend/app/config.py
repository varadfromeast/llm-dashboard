"""Application configuration."""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    APP_NAME: str = "Free LLM Leaderboard"
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/leaderboard.db"
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173", "http://frontend:3000",
     "https://d25u1eg12xdem5.cloudfront.net"]
    SCRAPE_INTERVAL_MINUTES: int = 30
    LOG_LEVEL: str = "INFO"

    # Scoring weights (must sum to 1.0)
    WEIGHT_CONTEXT_WINDOW: float = 0.25
    WEIGHT_RATE_LIMIT: float = 0.30
    WEIGHT_AGENTIC: float = 0.25
    WEIGHT_CODING: float = 0.20

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
