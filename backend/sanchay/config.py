from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./sanchay.db"
    anthropic_api_key: str | None = None
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:3001"]
    demand_proposal_write_enabled: bool = False  # Phase 2 feature flag; read-only by default
    review_period_months: float = 2.0  # Agent 04: max_qty = reorder_point + this many months of p50
    scheduler_enabled: bool = False  # off by default; weekly Mon 06:00 IST, daily 06:00 IST when on


settings = Settings()
