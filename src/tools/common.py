from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import Context

from config import Settings
from whoop_client import WhoopAPIError, WhoopAuthError, WhoopClientError, WhoopNoDataError
from whoop_client import WhoopClient

HANDLED_WHOOP_ERRORS = (
    WhoopAuthError,
    WhoopAPIError,
    WhoopNoDataError,
    WhoopClientError,
)


def format_milli_to_hours(milli: int | float | None) -> str:
    if milli is None:
        return "n/a"
    return f"{(float(milli) / 3_600_000):.2f} h"


def format_milli_to_minutes(milli: int | float | None) -> str:
    if milli is None:
        return "n/a"
    return f"{(float(milli) / 60_000):.1f} min"


def score_value(obj: dict[str, Any], key: str) -> Any:
    return obj.get("score", {}).get(key)


def build_error_message(error: Exception) -> str:
    return (
        "status: error\n"
        f"error_type: {error.__class__.__name__}\n"
        f"message: {error}"
    )


def as_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def summarize_trend(values: list[float]) -> str:
    if len(values) < 2:
        return "insufficient_data"
    delta = values[-1] - values[0]
    if abs(delta) < 1e-6:
        direction = "flat"
    elif delta > 0:
        direction = "up"
    else:
        direction = "down"
    return f"{delta:.2f} ({direction})"


def _extract_bearer_token(auth_header: str | None) -> str | None:
    if not auth_header:
        return None
    parts = auth_header.strip().split(" ", maxsplit=1)
    if len(parts) != 2:
        return None
    scheme, token = parts
    if scheme.lower() != "bearer":
        return None
    token = token.strip()
    return token or None


def _request_header(ctx: Context | None, name: str) -> str | None:
    if not ctx:
        return None
    request = ctx.request_context.request
    if not request:
        return None
    headers = getattr(request, "headers", None)
    if headers is None:
        return None
    value = headers.get(name)
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def build_client_for_request(
    settings: Settings,
    *,
    ctx: Context | None = None,
    access_token: str | None = None,
    refresh_token: str | None = None,
) -> WhoopClient:
    header_access_token = _extract_bearer_token(_request_header(ctx, "authorization"))
    header_refresh_token = _request_header(ctx, "x-whoop-refresh-token")
    return WhoopClient(
        settings,
        access_token=access_token or header_access_token,
        refresh_token=refresh_token or header_refresh_token,
    )
