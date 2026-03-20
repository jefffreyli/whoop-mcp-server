from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import httpx

from config import Settings


class WhoopClientError(Exception):
    """Base exception for Whoop client failures."""


class WhoopAuthError(WhoopClientError):
    """Raised for OAuth credential and token failures."""


class WhoopAPIError(WhoopClientError):
    """Raised for API responses that are not successful."""


class WhoopNoDataError(WhoopClientError):
    """Raised when expected Whoop data is unavailable."""


class WhoopClient:
    def __init__(
        self,
        settings: Settings,
        *,
        access_token: str | None = None,
        refresh_token: str | None = None,
    ) -> None:
        self._settings = settings
        self._access_token = (access_token or settings.whoop_access_token or "").strip() or None
        self._refresh_token = (refresh_token or settings.whoop_refresh_token or "").strip() or None
        self._http = httpx.AsyncClient(timeout=settings.whoop_http_timeout_seconds)

    async def __aenter__(self) -> "WhoopClient":
        return self

    async def __aexit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        await self._http.aclose()

    async def _refresh_access_token(self) -> None:
        if not self._refresh_token:
            raise WhoopAuthError(
                "No refresh token available. Provide a refresh token in runtime headers/arguments or set WHOOP_REFRESH_TOKEN."
            )
        payload = {
            "grant_type": "refresh_token",
            "refresh_token": self._refresh_token,
            "client_id": self._settings.whoop_client_id,
            "client_secret": self._settings.whoop_client_secret,
        }
        if self._settings.whoop_redirect_uri:
            payload["redirect_uri"] = self._settings.whoop_redirect_uri
        response = await self._http.post(self._settings.whoop_token_url, data=payload)
        if response.status_code >= 400:
            raise WhoopAuthError(
                f"Failed to refresh token ({response.status_code}): {response.text}"
            )
        token_data = response.json()
        new_access_token = token_data.get("access_token")
        new_refresh_token = token_data.get("refresh_token", self._refresh_token)

        if not new_access_token:
            raise WhoopAuthError("Token refresh succeeded but no access_token returned.")

        self._access_token = new_access_token
        self._refresh_token = new_refresh_token

    async def _send(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        retry_on_401: bool = True,
    ) -> httpx.Response:
        if not self._access_token:
            await self._refresh_access_token()

        url = f"{self._settings.whoop_api_base_url}{path}"
        headers = {"Authorization": f"Bearer {self._access_token}"}
        response = await self._http.request(method, url, headers=headers, params=params)

        if response.status_code == 401 and retry_on_401:
            await self._refresh_access_token()
            return await self._send(
                method, path, params=params, retry_on_401=False
            )

        return response

    async def _request_json(
        self, method: str, path: str, *, params: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        response = await self._send(method, path, params=params)
        if response.status_code >= 400:
            raise WhoopAPIError(
                f"Whoop API request failed ({response.status_code}) for {path}: {response.text}"
            )
        return response.json()

    @staticmethod
    def _first_record_or_error(data: dict[str, Any], label: str) -> dict[str, Any]:
        records = data.get("records", [])
        if not records:
            raise WhoopNoDataError(f"No {label} data is currently available.")
        return records[0]

    @staticmethod
    def _records(data: dict[str, Any]) -> list[dict[str, Any]]:
        records = data.get("records", [])
        return records if isinstance(records, list) else []

    async def get_latest_cycle(self) -> dict[str, Any]:
        data = await self._request_json("GET", "/v2/cycle", params={"limit": 1})
        return self._first_record_or_error(data, "cycle")

    async def get_cycles(
        self,
        *,
        limit: int = 7,
        start: datetime | None = None,
        end: datetime | None = None,
    ) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"limit": max(1, limit)}
        if start:
            params["start"] = start.astimezone(timezone.utc).isoformat()
        if end:
            params["end"] = end.astimezone(timezone.utc).isoformat()
        data = await self._request_json("GET", "/v2/cycle", params=params)
        return self._records(data)

    async def get_latest_sleep(self) -> dict[str, Any]:
        data = await self._request_json(
            "GET", "/v2/activity/sleep", params={"limit": 1}
        )
        return self._first_record_or_error(data, "sleep")

    async def get_sleeps(
        self,
        *,
        limit: int = 7,
        start: datetime | None = None,
        end: datetime | None = None,
    ) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"limit": max(1, limit)}
        if start:
            params["start"] = start.astimezone(timezone.utc).isoformat()
        if end:
            params["end"] = end.astimezone(timezone.utc).isoformat()
        data = await self._request_json("GET", "/v2/activity/sleep", params=params)
        return self._records(data)

    async def get_latest_recovery(self) -> dict[str, Any]:
        data = await self._request_json("GET", "/v2/recovery", params={"limit": 1})
        return self._first_record_or_error(data, "recovery")

    async def get_recoveries(
        self,
        *,
        limit: int = 7,
        start: datetime | None = None,
        end: datetime | None = None,
    ) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"limit": max(1, limit)}
        if start:
            params["start"] = start.astimezone(timezone.utc).isoformat()
        if end:
            params["end"] = end.astimezone(timezone.utc).isoformat()
        data = await self._request_json("GET", "/v2/recovery", params=params)
        return self._records(data)

    async def get_workouts(
        self,
        *,
        limit: int = 10,
        start: datetime | None = None,
        end: datetime | None = None,
    ) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"limit": max(1, limit)}
        if start:
            params["start"] = start.astimezone(timezone.utc).isoformat()
        if end:
            params["end"] = end.astimezone(timezone.utc).isoformat()
        data = await self._request_json("GET", "/v2/activity/workout", params=params)
        return self._records(data)

    async def get_workout(self, workout_id: str) -> dict[str, Any]:
        workout_id = workout_id.strip()
        if not workout_id:
            raise WhoopClientError("workout_id cannot be empty.")
        return await self._request_json("GET", f"/v2/activity/workout/{workout_id}")

    async def get_profile_basic(self) -> dict[str, Any]:
        return await self._request_json("GET", "/v2/user/profile/basic")

    async def get_body_measurements(self) -> dict[str, Any]:
        return await self._request_json("GET", "/v2/user/measurement/body")
