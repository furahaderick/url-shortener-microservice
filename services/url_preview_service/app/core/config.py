from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Env var must be JSON for lists
    # e.g. CORS_ALLOWED_ORIGINS='["http://localhost:8000"]'
    cors_allowed_origins: list[str] = ["http://localhost:8000", "http://localhost:3000"]

    fetch_timeout: float = 5.0
    fetch_max_retries: int = 3
    fetch_backoff_base: float = 0.5  # 0.5s, 1s, 2s...

    breaker_failure_threshold: int = 3
    breaker_cooldown_seconds: int = 60


settings = Settings()
