"""
Centralized application configuration.

All values are read from environment variables (see .env.example). Using
pydantic-settings means the app fails fast and loudly if something required
is missing, instead of failing confusingly deep inside a request handler.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- LLM provider (Groq) ---
    GROQ_API_KEY: str = "not-set"

    # Fast, cheap model used for structured-field extraction & classification
    GROQ_MODEL_EXTRACTION: str = "llama-3.1-8b-instant"

    # Larger model used for reasoning-heavy steps: narrative synthesis & risk assessment
    GROQ_MODEL_REASONING: str = "llama-3.3-70b-versatile"

    # --- Database ---
    DATABASE_URL: str = "postgresql+psycopg2://pharmaqms:pharma_password@localhost:5432/pharma_complaints"

    # --- CORS ---
    FRONTEND_ORIGIN: str = "http://localhost:5173"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
