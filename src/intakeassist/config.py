"""App settings, read from environment variables / .env via pydantic-settings."""

from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse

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
    db_pool_max_size: int = 5

    # Public demo (Task 13). Off locally. In demo mode the UI asks for the access code,
    # every uncached LLM call is recorded in llm_usage, and new chats stop for the day
    # when the spend or the session count reaches the limit.
    demo_mode: bool = False
    demo_access_code: str = ""
    daily_budget_usd: float = 0.50
    max_sessions_per_day: int = 40
    demo_chat_max_age_hours: int = 24

    # USD per million tokens (input, output), for the demo spend cap and the eval meter.
    haiku_price_input: float = 0.10
    haiku_price_output: float = 0.50
    sonnet_price_input: float = 2.00
    sonnet_price_output: float = 10.00

    def prices(self) -> dict[str, tuple[float, float]]:
        return {
            self.haiku_model: (self.haiku_price_input, self.haiku_price_output),
            self.sonnet_model: (self.sonnet_price_input, self.sonnet_price_output),
        }


LOCAL_DB_HOSTS = {"localhost", "127.0.0.1", "host.docker.internal", "db"}


def demo_problems(settings: Settings) -> list[str]:
    """Why the app must not start in demo mode (empty list = fine). Fail closed."""
    if not settings.demo_mode:
        return []
    problems = []
    if not settings.demo_access_code.strip():
        problems.append("DEMO_MODE is on but DEMO_ACCESS_CODE is empty")
    host = urlparse(settings.database_url).hostname or ""
    if host not in LOCAL_DB_HOSTS and "sslmode=require" not in settings.database_url:
        problems.append("DATABASE_URL for a remote database must include sslmode=require")
    if settings.daily_budget_usd < 0 or settings.max_sessions_per_day < 0:
        problems.append("DAILY_BUDGET_USD and MAX_SESSIONS_PER_DAY must not be negative")
    return problems


class DemoConfigError(RuntimeError):
    pass


def check_demo_settings(settings: Settings | None = None) -> None:
    """Raise DemoConfigError if demo mode is misconfigured (the app refuses to start)."""
    problems = demo_problems(settings or get_settings())
    if problems:
        raise DemoConfigError("; ".join(problems))


@lru_cache
def get_settings() -> Settings:
    return Settings()
