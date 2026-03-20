from __future__ import annotations

from typing import Any

from whoop_client import WhoopAPIError, WhoopAuthError, WhoopClientError, WhoopNoDataError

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
