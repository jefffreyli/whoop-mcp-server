from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv, set_key


@dataclass(frozen=True)
class Settings:
    whoop_client_id: str
    whoop_client_secret: str
    whoop_refresh_token: str
    whoop_access_token: str | None
    whoop_redirect_uri: str | None
    whoop_api_base_url: str
    whoop_token_url: str
    whoop_http_timeout_seconds: float
    whoop_env_file: str


def _require_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def load_settings() -> Settings:
    default_env_file = Path(__file__).resolve().parent.parent / ".env"
    configured_env_file = os.getenv("WHOOP_ENV_FILE", "").strip()
    env_file = (
        Path(configured_env_file).expanduser()
        if configured_env_file
        else default_env_file
    )
    load_dotenv(dotenv_path=env_file)

    timeout = float(os.getenv("WHOOP_HTTP_TIMEOUT_SECONDS", "20"))
    if timeout <= 0:
        raise ValueError("WHOOP_HTTP_TIMEOUT_SECONDS must be > 0")

    return Settings(
        whoop_client_id=_require_env("WHOOP_CLIENT_ID"),
        whoop_client_secret=_require_env("WHOOP_CLIENT_SECRET"),
        whoop_refresh_token=_require_env("WHOOP_REFRESH_TOKEN"),
        whoop_access_token=os.getenv("WHOOP_ACCESS_TOKEN", "").strip() or None,
        whoop_redirect_uri=os.getenv("WHOOP_REDIRECT_URI", "").strip() or None,
        whoop_api_base_url=os.getenv(
            "WHOOP_API_BASE_URL", "https://api.prod.whoop.com/developer"
        ).rstrip("/"),
        whoop_token_url=os.getenv(
            "WHOOP_TOKEN_URL", "https://api.prod.whoop.com/oauth/oauth2/token"
        ).strip(),
        whoop_http_timeout_seconds=timeout,
        whoop_env_file=str(env_file),
    )


def persist_rotated_tokens(
    env_file: str, access_token: str, refresh_token: str | None
) -> None:
    """Persist newly rotated tokens so restarts do not use stale values."""
    set_key(env_file, "WHOOP_ACCESS_TOKEN", access_token, quote_mode="never")
    if refresh_token:
        set_key(env_file, "WHOOP_REFRESH_TOKEN", refresh_token, quote_mode="never")
