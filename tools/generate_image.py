from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools._client import SporkApiError, SporkClient


class GenerateImageTool(Tool):
    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        prompt = (tool_parameters.get("prompt") or "").strip()
        if not prompt:
            yield self.create_text_message("Error: prompt is required.")
            return

        payload: dict[str, Any] = {
            "prompt": prompt,
            "model": tool_parameters.get("model") or "klein-4b",
            "aspect_ratio": tool_parameters.get("aspect_ratio") or "1:1",
            "transparent_background": bool(tool_parameters.get("transparent_background", False)),
        }
        try:
            client = SporkClient(self.runtime.credentials.get("api_key", ""))
            data = client.post_tool("/v1/image-generate", payload)
        except SporkApiError as exc:
            yield self.create_text_message(f"Error: {exc}")
            return

        yield self.create_json_message(data)
        out_url = data.get("url") or ""
        if out_url:
            yield self.create_text_message(f"Image generated: {out_url}")
        else:
            yield self.create_text_message("Image generated successfully.")
