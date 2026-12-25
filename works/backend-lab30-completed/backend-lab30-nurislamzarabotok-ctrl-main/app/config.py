from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Live auction API"
    database_url: str = "sqlite:///auction.db"
    secret_key: str
    access_token_minutes: int = 15
    refresh_token_days: int = 7
    max_page_size: int = 50
    upload_dir: str = "uploads"
    avatar_max_bytes: int = 1_000_000
    login_attempts: int = 5
    actions_per_minute: int = 30
    log_level: str = "INFO"
    redis_url: str = ""
    cache_seconds: int = 60
    cors_origins: list[str] = ["http://127.0.0.1:5500", "http://localhost:5500"]

    @field_validator("database_url")
    @classmethod
    def use_psycopg(cls, url: str) -> str:
        for start in ("postgres://", "postgresql://"):
            if url.startswith(start):
                return "postgresql+psycopg://" + url.removeprefix(start)
        return url


settings = Settings()
