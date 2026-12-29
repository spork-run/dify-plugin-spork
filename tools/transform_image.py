from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools._client import SporkApiError, SporkClient, validate_public_http_url


class TransformImageTool(Tool):
    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        try:
            image_url = validate_public_http_url(tool_parameters.get("image_url"), "image_url")
            payload: dict[str, Any] = {
                "image_url": image_url,
                "format": tool_parameters.get("format") or "webp",
                "upscale": bool(tool_parameters.get("upscale", False)),
            }
            for int_field in ("width", "height", "quality"):
                raw_val = tool_parameters.get(int_field)
                if raw_val is not None and raw_val != "":
                    payload[int_field] = int(raw_val)
            client = SporkClient(self.runtime.credentials.get("api_key", ""))
            data = client.post_tool("/v1/image", payload)
        except (SporkApiError, ValueError, TypeError) as exc:
            yield self.create_text_message(f"Error: {exc}")
            return

        yield self.create_json_message(data)
        out_url = data.get("url") or ""
        if out_url:
            yield self.create_text_message(f"Image transformed: {out_url}")
        else:
            yield self.create_text_message("Image transformed successfully.")
