"""
Central application configuration.

All values are pulled from environment variables (see .env.example at the repo
root). We use pydantic-settings so config is validated once at startup and
imported everywhere else as a singleton (`settings`).
"""
from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- Database -----------------------------------------------------
    # Postgres connection string (Supabase / Railway). Falls back to a local
    # sqlite file so the app is runnable with zero external setup while you
    # wire up your Postgres instance.
    database_url: str = "sqlite:///./lenny.db"

    # --- LLM provider toggle ------------------------------------------
    # "cloud" -> Anthropic Claude API
    # "local" -> Ollama running on the evaluator's machine
    llm_provider: Literal["cloud", "local"] = "local"

    # Cloud (Anthropic)
    anthropic_api_key: str | None = None
    anthropic_model: str = "claude-sonnet-4-6"

    # Local (Ollama)
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "llama3.1"

    # --- RAG ------------------------------------------------------------
    transcripts_repo_url: str = "https://github.com/ChatPRD/lennys-podcast-transcripts.git"
    data_dir: str = "./data"
    chunk_size: int = 900
    chunk_overlap: int = 150
    top_k: int = 6

    # --- App --------------------------------------------------------------
    cors_origins: list[str] = ["http://localhost:3000"]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
