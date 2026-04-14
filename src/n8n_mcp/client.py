"""Async HTTP client for the N8N REST API."""

from __future__ import annotations

import json
from typing import Any

import httpx

from n8n_mcp.config import Settings


WRITE_DISABLED = json.dumps({
    "error": "Write operations are disabled. Set N8N_MCP_WRITE_MODE=true to enable.",
    "hint": "This is a safety feature to prevent accidental modifications.",
})


class N8NClient:
    """Async wrapper around the N8N public REST API (/api/v1)."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._base = settings.base_url.rstrip("/") + "/api/v1"
        self._http = httpx.AsyncClient(
            base_url=self._base,
            headers={"X-N8N-API-KEY": settings.api_key},
            timeout=settings.timeout,
        )

    async def __aenter__(self) -> "N8NClient":
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.close()

    # -- low-level HTTP -------------------------------------------------

    async def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        body: dict[str, Any] | list | None = None,
    ) -> dict[str, Any] | list:
        """Execute an HTTP request and return parsed JSON."""
        try:
            resp = await self._http.request(
                method,
                path,
                params=_strip_none(params),
                json=body,
            )
            resp.raise_for_status()
            if resp.status_code == 204:
                return {"status": "success"}
            return resp.json()
        except httpx.HTTPStatusError as exc:
            return _error_from_response(exc.response)
        except httpx.TimeoutException:
            return {"error": "Request timed out", "status_code": 408}
        except httpx.ConnectError:
            return {
                "error": f"Cannot connect to N8N at {self._settings.base_url}",
                "hint": "Ensure N8N is running and N8N_MCP_BASE_URL is correct.",
                "status_code": 503,
            }

    async def get(self, path: str, **params: Any) -> dict | list:
        return await self._request("GET", path, params=params)

    async def post(self, path: str, body: dict | list | None = None, **params: Any) -> dict | list:
        return await self._request("POST", path, body=body, params=params)

    async def put(self, path: str, body: dict | list | None = None) -> dict | list:
        return await self._request("PUT", path, body=body)

    async def patch(self, path: str, body: dict | list | None = None) -> dict | list:
        return await self._request("PATCH", path, body=body)

    async def delete(self, path: str, **params: Any) -> dict | list:
        return await self._request("DELETE", path, params=params)

    # -- pagination -----------------------------------------------------

    async def paginate(
        self,
        path: str,
        *,
        limit: int | None = None,
        **params: Any,
    ) -> list[dict]:
        """Auto-paginate a list endpoint using N8N's cursor-based pagination.

        Returns all items across all pages.
        """
        limit = limit or self._settings.max_items
        items: list[dict] = []
        cursor: str | None = None

        while True:
            p: dict[str, Any] = {**params, "limit": min(limit, 250)}
            if cursor:
                p["cursor"] = cursor

            data = await self.get(path, **p)

            if isinstance(data, dict) and "error" in data:
                return [data]  # propagate error

            if isinstance(data, dict) and "data" in data:
                page_items = data["data"]
                items.extend(page_items)
                cursor = data.get("nextCursor")
            elif isinstance(data, list):
                items.extend(data)
                break
            else:
                items.append(data)
                break

            if not cursor or len(items) >= limit:
                break

        return items[:limit]

    # -- write guard ----------------------------------------------------

    def require_write(self) -> str | None:
        """Return error JSON string if write_mode is disabled, else None."""
        if not self._settings.write_mode:
            return WRITE_DISABLED
        return None

    # -- webhook --------------------------------------------------------

    async def trigger_webhook(
        self,
        webhook_path: str,
        *,
        method: str = "POST",
        data: dict | None = None,
        headers: dict[str, str] | None = None,
    ) -> dict | list:
        """Trigger an N8N workflow via its webhook URL."""
        clean_path = webhook_path.strip("/")
        if not clean_path or ".." in clean_path or clean_path.startswith("http"):
            return {"error": f"Invalid webhook path: '{webhook_path}'", "status_code": 400}
        url = f"{self._settings.base_url.rstrip('/')}/webhook/{clean_path}"
        req_headers = dict(headers or {})

        if self._settings.webhook_username and self._settings.webhook_password:
            import base64
            creds = base64.b64encode(
                f"{self._settings.webhook_username}:{self._settings.webhook_password}".encode()
            ).decode()
            req_headers["Authorization"] = f"Basic {creds}"

        try:
            resp = await self._http.request(
                method, url, json=data, headers=req_headers
            )
            resp.raise_for_status()
            return resp.json()
        except httpx.HTTPStatusError as exc:
            return _error_from_response(exc.response)
        except httpx.TimeoutException:
            return {"error": "Webhook request timed out", "status_code": 408}

    # -- lifecycle ------------------------------------------------------

    async def close(self) -> None:
        await self._http.aclose()


def _strip_none(params: dict[str, Any] | None) -> dict[str, Any] | None:
    if params is None:
        return None
    return {k: v for k, v in params.items() if v is not None}


def _error_from_response(resp: httpx.Response) -> dict[str, Any]:
    try:
        body = resp.json()
        msg = body.get("message", body.get("error", resp.text))
    except (ValueError, KeyError):
        msg = resp.text
    return {"error": msg, "status_code": resp.status_code}
