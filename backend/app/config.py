"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for BriefReady backend."""

    app_name: str = "BriefReady API"
    app_version: str = "1.0.0"

    llm_provider: str = "openai"
    llm_api_key: str = ""
    llm_model: str = "gpt-4o-mini"
    llm_base_url: str = ""
    llm_timeout_seconds: int = 25
    force_demo_mode: bool = False

    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_live_ai_configured(self) -> bool:
        return bool(self.llm_api_key.strip()) and not self.force_demo_mode


@lru_cache
def get_settings() -> Settings:
    return Settings()

