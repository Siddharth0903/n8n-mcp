"""Configuration management using Pydantic Settings."""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="N8N_MCP_", env_file=".env")

    # Connection
    base_url: str = "http://localhost:5678"
    api_key: str = ""

    # Webhook support (optional)
    webhook_username: str = ""
    webhook_password: str = ""

    # Safety
    write_mode: bool = False
    timeout: int = 30
    max_items: int = 100


settings = Settings()
