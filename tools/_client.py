from __future__ import annotations

import json
import urllib.error
import urllib.request
import uuid
from typing import Any

API_BASE_URL = "https://api.spork.run"
DEFAULT_TIMEOUT_SECONDS = 60
USER_AGENT = "dify-plugin-spork/0.1.0"


class SporkApiError(Exception):
    """Raised when the Spork API rejects or fails a request."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class SporkClient:
    """Minimal Python stdlib HTTPS client for the fixed Spork API origin."""

    def __init__(self, api_key: str, timeout: int = DEFAULT_TIMEOUT_SECONDS) -> None:
        cleaned = (api_key or "").strip()
        if not cleaned:
            raise SporkApiError("Spork API key is missing.")
        self._api_key = cleaned
        self._timeout = timeout

    def _request(
        self,
        method: str,
        path: str,
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if not path.startswith("/v1/"):
            raise SporkApiError("Unsupported Spork API path.")

        url = f"{API_BASE_URL}{path}"
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        }
        data: bytes | None = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            headers["Idempotency-Key"] = f"dify-{uuid.uuid4()}"
            data = json.dumps(payload).encode("utf-8")

        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self._timeout) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw.strip() else {}
        except urllib.error.HTTPError as exc:
            detail = f"Spork API returned HTTP {exc.code}."
            try:
                err_raw = exc.read().decode("utf-8", errors="ignore")
                err_obj = json.loads(err_raw) if err_raw.strip() else {}
                msg = err_obj.get("message") or err_obj.get("error")
                if isinstance(msg, str) and msg.strip():
                    detail = f"Spork API error ({exc.code}): {msg.strip()}"
            except Exception:
                pass
            if exc.code == 401:
                detail = "Invalid Spork API key (HTTP 401). Verify your key in the Spork dashboard."
            elif exc.code == 402:
                detail = "Insufficient Spork usage balance (HTTP 402). Add more credits in the Spork dashboard."
            raise SporkApiError(detail, status_code=exc.code) from None
        except urllib.error.URLError as exc:
            reason = getattr(exc, "reason", exc)
            raise SporkApiError(f"Could not reach api.spork.run: {reason}") from None
        except TimeoutError:
            raise SporkApiError("Spork API request timed out.") from None
        except json.JSONDecodeError:
            raise SporkApiError("Spork API returned a non-JSON response.") from None

    def verify_credentials(self) -> dict[str, Any]:
        return self._request("GET", "/v1/balance")

    def post_tool(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        cleaned = {k: v for k, v in payload.items() if v is not None and v != ""}
        return self._request("POST", path, cleaned)


def validate_public_http_url(raw: Any, field_name: str) -> str:
    value = (str(raw or "")).strip()
    if not value:
        raise SporkApiError(f"{field_name} is required.")
    if not (value.startswith("https://") or value.startswith("http://")):
        raise SporkApiError(f"{field_name} must start with http:// or https://.")
    return value
