"""App settings, read from environment variables / .env via pydantic-settings."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    anthropic_api_key: str = ""
    haiku_model: str = "claude-haiku-5-5"
    sonnet_model: str = "claude-sonnet-5-5"

    database_url: str = "postgresql://intake:intake_dev_only@localhost:5434/intakeassist"

    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""
    langfuse_host: str = "https://cloud.langfuse.com"

    rules_path: Path = Path("rules/rules.yaml")
    max_turns: int = 8
    llm_cache_dir: Path = Path(".cache/llm")


@lru_cache
def get_settings() -> Settings:
    return Settings()
