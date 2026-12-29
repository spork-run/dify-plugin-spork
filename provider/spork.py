from __future__ import annotations

from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from tools._client import SporkApiError, SporkClient


class SporkProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        api_key = (credentials.get("api_key") or "").strip()
        if not api_key:
            raise ToolProviderCredentialValidationError("A Spork API key is required.")
        try:
            SporkClient(api_key).verify_credentials()
        except SporkApiError as exc:
            raise ToolProviderCredentialValidationError(str(exc)) from None
