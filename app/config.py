"""Application configuration loaded from environment variables."""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


def _default_database_url() -> str:
    env_url = os.getenv("DATABASE_URL")
    if env_url:
        return env_url
    # Vercel serverless filesystem is read-only except /tmp.
    if os.getenv("VERCEL"):
        return "sqlite:////tmp/parksaathi.db"
    return "sqlite:///./parksaathi.db"


@dataclass(frozen=True)
class Settings:
    database_url: str = _default_database_url()
    phone_hash_salt: str = os.getenv("PHONE_HASH_SALT", "dev-insecure-salt-change-me")
    admin_password: str = os.getenv("ADMIN_PASSWORD", "parksaathi-admin")
    admin_username: str = os.getenv("ADMIN_USERNAME", "admin")
    twilio_account_sid: str = os.getenv("TWILIO_ACCOUNT_SID", "")
    twilio_auth_token: str = os.getenv("TWILIO_AUTH_TOKEN", "")
    twilio_validate: bool = os.getenv("TWILIO_VALIDATE", "false").lower() in ("1", "true", "yes")
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    log_level: str = os.getenv("LOG_LEVEL", "INFO").upper()

    # Core parking search & decay settings
    search_radius_m: float = 600.0
    walking_speed_m_per_min: float = 80.0
    decay_likely_free_minutes: int = 45
    decay_unknown_minutes: int = 120
    load_spread_window_minutes: int = 10
    load_spread_user_threshold: int = 3
    session_ttl_minutes: int = 30
    fuzzy_match_threshold: float = 75.0


settings = Settings()


def configure_logging() -> None:
    """Configure structured-style logging across the app."""
    logging.basicConfig(
        level=getattr(logging, settings.log_level, logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
