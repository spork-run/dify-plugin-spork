from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools._client import SporkApiError, SporkClient, validate_public_http_url


class RemoveBackgroundTool(Tool):
    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        try:
            image_url = validate_public_http_url(tool_parameters.get("image_url"), "image_url")
            payload: dict[str, Any] = {
                "image_url": image_url,
                "format": tool_parameters.get("format") or "png",
                "bg_color": (tool_parameters.get("bg_color") or "").strip() or None,
                "crop": bool(tool_parameters.get("crop", False)),
            }
            client = SporkClient(self.runtime.credentials.get("api_key", ""))
            data = client.post_tool("/v1/bg-remove", payload)
        except SporkApiError as exc:
            yield self.create_text_message(f"Error: {exc}")
            return

        yield self.create_json_message(data)
        out_url = data.get("url") or ""
        if out_url:
            yield self.create_text_message(f"Background removed: {out_url}")
        else:
            yield self.create_text_message("Background removed successfully.")
