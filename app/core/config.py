"""
Centralized configuration. Values are read from environment variables / .env.
Never hardcode secrets — everything sensitive flows through here.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- AI provider ---
    groq_api_key: str = ""
    groq_model_primary: str = "llama-3.3-70b-versatile"
    groq_model_fallback_1: str = "qwen/qwen3-32b"
    groq_model_fallback_2: str = "deepseek-r1-distill-llama-70b"

    # --- Auth ---
    jwt_secret: str = "insecure-dev-secret-change-me"
    jwt_expire_minutes: int = 480

    # --- Data layer (optional — mock scaffold works without these) ---
    database_url: str = ""
    redis_url: str = ""
    neo4j_uri: str = ""
    qdrant_url: str = ""

    # --- CORS ---
    cors_origins: str = "http://localhost:3000"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def groq_model_chain(self) -> list[str]:
        """Ordered fallback chain — never hardcode a single model."""
        return [self.groq_model_primary, self.groq_model_fallback_1, self.groq_model_fallback_2]


settings = Settings()
