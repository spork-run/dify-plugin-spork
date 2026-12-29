from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools._client import SporkApiError, SporkClient, validate_public_http_url


class ScreenshotWebsiteTool(Tool):
    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        url = (tool_parameters.get("url") or "").strip()
        html = (tool_parameters.get("html") or "").strip()
        if not url and not html:
            yield self.create_text_message("Error: Provide either url or html to capture a screenshot.")
            return

        payload: dict[str, Any] = {
            "viewport_preset": tool_parameters.get("viewport_preset") or "desktop",
            "full_page": bool(tool_parameters.get("full_page", False)),
            "type": tool_parameters.get("type") or "png",
            "block_banners": bool(tool_parameters.get("block_banners", True)),
        }
        try:
            if url:
                payload["url"] = validate_public_http_url(url, "url")
            else:
                payload["html"] = html
            client = SporkClient(self.runtime.credentials.get("api_key", ""))
            data = client.post_tool("/v1/screenshot", payload)
        except SporkApiError as exc:
            yield self.create_text_message(f"Error: {exc}")
            return

        yield self.create_json_message(data)
        out_url = data.get("url") or ""
        if out_url:
            yield self.create_text_message(f"Screenshot captured: {out_url}")
        else:
            yield self.create_text_message("Screenshot captured successfully.")
