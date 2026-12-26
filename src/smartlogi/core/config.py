from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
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

    chatbot_space: str = "bahaztariq/customer-support-test"
    chatbot_api_key: str | None = None  # optional HF token (ZeroGPU quota)
    chatbot_model: str = "lora"
    chatbot_timeout_seconds: int = 120

    secret_key: SecretStr
    algorithm: Literal["HS256"] = "HS256"
    access_token_expire_minutes: int = Field(default=30, gt=0)

    # optional first GESTIONNAIRE account, created by `python -m smartlogi.seed`
    gestionnaire_email: str | None = None
    gestionnaire_password: SecretStr | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
