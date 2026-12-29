from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools._client import SporkApiError, SporkClient, validate_public_http_url


class UrlToMarkdownTool(Tool):
    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        try:
            url = validate_public_http_url(tool_parameters.get("url"), "url")
            payload: dict[str, Any] = {
                "url": url,
                "only_main_content": bool(tool_parameters.get("only_main_content", True)),
                "source": tool_parameters.get("source") or "auto",
            }
            client = SporkClient(self.runtime.credentials.get("api_key", ""))
            data = client.post_tool("/v1/markdown", payload)
        except SporkApiError as exc:
            yield self.create_text_message(f"Error: {exc}")
            return

        yield self.create_json_message(data)
        markdown = data.get("markdown") or ""
        yield self.create_text_message(markdown if isinstance(markdown, str) else str(markdown))
