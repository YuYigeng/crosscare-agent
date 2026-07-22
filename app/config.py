from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "CrossCare Agent API"
    app_env: str = "development"
    database_url: str = "sqlite:///./crosscare.db"
    crosscare_api_key: str = "demo-crosscare-key"
    demo_reference_date: str = "2026-07-01"
    rate_limit_per_minute: int = 60
    approval_secret: str = "demo-approval-secret-change-me"
    approval_ttl_seconds: int = 300

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
