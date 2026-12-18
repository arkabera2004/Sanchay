from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./sanchay.db"
    anthropic_api_key: str | None = None
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:3001"]
    demand_proposal_write_enabled: bool = False  # Phase 2 feature flag; read-only by default
    scheduler_enabled: bool = False  # off by default; weekly Mon 06:00 IST, daily 06:00 IST when on
    data_mode: str = "synthetic"  # synthetic | benchmark | cris — Round 4 R10/R11
    # review_period_months moved to sanchay/rules/rulebook.toml (Round 4 R2) — policy
    # constants live in one place now, not split between env vars and the rule book.


settings = Settings()
