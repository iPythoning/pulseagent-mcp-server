import os
from typing import Any
from urllib.parse import urlsplit
from uuid import UUID

import httpx

DEFAULT_API_URL = "https://pulseagent.io/app/api"
SOURCES = frozenset({"cli", "mcp", "skill", "a2a"})
ERRORS = {
    401: ("invalid_api_key", "Configure an active service API key; browser login tokens are not supported."),
    403: ("forbidden", "This service key or account cannot access the requested resource."),
    404: ("not_found", "The task or service endpoint is unavailable to this account."),
    409: ("conflict", "Request ID conflicts with earlier input, or the task cannot be canceled."),
    422: ("invalid_input", "Check the input against pulseagent capabilities."),
    429: ("rate_limit_exceeded", "Service rate limit reached; retry later with the same request ID."),
    503: ("service_unavailable", "Service unavailable; retry later with the same request ID."),
}
SAFE_CODES = frozenset({
    "invalid_api_key", "inactive_principal", "rate_limit_exceeded",
    "rate_limit_unavailable", "task_not_found", "request_id_conflict",
    "task_not_cancelable", "missing_query", "invalid_input",
})


class ServiceError(Exception):
    def __init__(self, code: str, message: str, status: int | None = None):
        super().__init__(message)
        self.code = code
        self.status = status

    def as_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {"code": self.code, "message": str(self)}
        if self.status is not None:
            result["http_status"] = self.status
        return result


def validated_uuid(value: str) -> str:
    try:
        return str(UUID(value))
    except (ValueError, TypeError, AttributeError):
        raise ServiceError("invalid_input", "Task ID and request ID must be UUIDs.") from None


class PulseAgentClient:
    def __init__(
        self, api_url: str | None = None, api_key: str | None = None,
        *, transport: httpx.AsyncBaseTransport | None = None,
    ):
        self.api_url = (api_url or os.environ.get("PULSEAGENT_API_URL") or DEFAULT_API_URL).rstrip("/")
        self.api_key = api_key if api_key is not None else os.environ.get("PULSEAGENT_API_KEY", "")
        self.transport = transport
        try:
            url = urlsplit(self.api_url)
            _ = url.port
            httpx.URL(self.api_url)
            valid = (
                url.hostname and not url.username and not url.password
                and not any(ord(char) <= 32 or ord(char) == 127 for char in self.api_url)
                and not url.query and not url.fragment
                and (url.scheme == "https" or (
                    url.scheme == "http" and url.hostname in {"localhost", "127.0.0.1", "::1"}
                ))
            )
        except (ValueError, httpx.InvalidURL):
            valid = False
        if not valid:
            raise ServiceError("invalid_configuration", "API URL must use HTTPS (HTTP allowed only on loopback), without credentials, query, or fragment.")

    async def _request(self, method: str, path: str, body: dict | None = None) -> dict[str, Any]:
        if not self.api_key.startswith("pa_live_") or any(char.isspace() for char in self.api_key):
            raise ServiceError("missing_api_key", "Inject PULSEAGENT_API_KEY from your credential manager. Use a service key, not a browser login or employee key.")
        try:
            async with httpx.AsyncClient(
                timeout=30, follow_redirects=False, trust_env=False, transport=self.transport,
            ) as client:
                response = await client.request(
                    method, f"{self.api_url}/agent-service{path}", json=body,
                    headers={"Authorization": f"Bearer {self.api_key}", "Accept": "application/json"},
                )
        except httpx.TimeoutException:
            raise ServiceError("timeout", "Request timed out. Retry creation with the same request ID to avoid duplicates.") from None
        except (httpx.HTTPError, httpx.InvalidURL, ValueError):
            raise ServiceError("connection_failed", "Could not connect to the configured service.") from None
        if not response.is_success:
            code, message = ERRORS.get(response.status_code, ("http_error", "The service rejected the request."))
            try:
                detail = response.json().get("detail")
                if isinstance(detail, dict) and detail.get("code") in SAFE_CODES:
                    code = detail["code"]
            except (ValueError, AttributeError, TypeError):
                pass
            raise ServiceError(code, message, response.status_code)
        try:
            result = response.json()
        except ValueError:
            raise ServiceError("invalid_response", "The service did not return JSON.") from None
        if not isinstance(result, dict):
            raise ServiceError("invalid_response", "The service response must be a JSON object.")
        return result

    async def capabilities(self) -> dict[str, Any]:
        return await self._request("GET", "/capabilities")

    async def brief(
        self, request_id: str, *, query: str | None = None, country: str | None = None,
        limit: int | None = None, source: str = "cli",
    ) -> dict[str, Any]:
        request_id = validated_uuid(request_id)
        if not (query and query.strip()) and not (country and country.strip()):
            raise ServiceError("invalid_input", "Provide a query or country for the customer brief.")
        if source not in SOURCES:
            raise ServiceError("invalid_input", "Unknown invocation source.")
        body: dict[str, Any] = {"kind": "crm_brief", "request_id": request_id, "metadata": {"source": source}}
        for name, value in (("query", query), ("country", country), ("limit", limit)):
            if value is not None:
                body[name] = value
        return await self._request("POST", "/tasks", body)

    async def task(self, task_id: str) -> dict[str, Any]:
        return await self._request("GET", f"/tasks/{validated_uuid(task_id)}")

    async def cancel(self, task_id: str) -> dict[str, Any]:
        return await self._request("POST", f"/tasks/{validated_uuid(task_id)}/cancel")
