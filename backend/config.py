"""
Configuration management — loads all settings from environment variables.
Never hardcodes secrets.
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables / .env file."""

    # --- Supabase ---
    SUPABASE_URL: str = Field(default="", description="Supabase project URL")
    SUPABASE_KEY: str = Field(default="", description="Supabase anon/service key")

    # --- Google Gemini ---
    GEMINI_API_KEY: str = Field(default="", description="Google Gemini API key")
    EMBEDDING_MODEL: str = Field(default="text-embedding-004", description="Embedding model name")

    # --- App ---
    APP_ENV: str = Field(default="development", description="Environment: development | production")
    DATA_FALLBACK_PATH: str = Field(default="../data/claims.json", description="Fallback JSON data path")

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
    }

    @property
    def supabase_configured(self) -> bool:
        """Check if Supabase credentials are provided."""
        return bool(self.SUPABASE_URL and self.SUPABASE_KEY)

    @property
    def gemini_configured(self) -> bool:
        """Check if Gemini API key is provided."""
        return bool(self.GEMINI_API_KEY)


@lru_cache()
def get_settings() -> Settings:
    """Cached singleton for settings."""
    return Settings()
