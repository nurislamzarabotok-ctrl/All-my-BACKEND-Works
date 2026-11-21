"""Settings read from .env: the data file and the log level."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="TASKS_")

    data_file: str = "tasks.json"
    log_level: str = "INFO"


settings = Settings()
