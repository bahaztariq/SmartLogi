from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str
    environment: str
    debug: bool
    log_level: str

    cors_allowed_origins: list[str] = ["http://localhost:8080", "http://127.0.0.1:8080"]

    postgres_user: str
    postgres_password: str
    postgres_db: str

    database_url: str

    chatbot_api_url: str
    chatbot_api_key: str
    chatbot_model: str
    chatbot_timeout_seconds: int

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
