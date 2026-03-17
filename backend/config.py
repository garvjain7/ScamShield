from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    DATABASE_URL: str
    REDIS_URL: str
    GOOGLE_CSE_API_KEY: str = ""
    GOOGLE_CSE_ID: str = ""
    API_SECRET_KEY: str = "dev-secret"
    ENVIRONMENT: str = "development"
    ALLOWED_ORIGINS: str = "*"

    # Scoring thresholds
    SCAM_THRESHOLD: int = 75
    SUSPICIOUS_THRESHOLD: int = 35

    # Redis TTL
    REDIS_TTL_SECONDS: int = 86400   # 24 hours

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
