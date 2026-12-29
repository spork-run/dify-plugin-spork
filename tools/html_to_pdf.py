from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools._client import SporkApiError, SporkClient, validate_public_http_url


class HtmlToPdfTool(Tool):
    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        html = (tool_parameters.get("html") or "").strip()
        url = (tool_parameters.get("url") or "").strip()
        if not html and not url:
            yield self.create_text_message("Error: Provide either html or url to render a PDF.")
            return

        payload: dict[str, Any] = {
            "format": tool_parameters.get("format") or "a4",
            "landscape": bool(tool_parameters.get("landscape", False)),
            "print_background": bool(tool_parameters.get("print_background", True)),
        }
        try:
            if url:
                payload["url"] = validate_public_http_url(url, "url")
            else:
                payload["html"] = html
            client = SporkClient(self.runtime.credentials.get("api_key", ""))
            data = client.post_tool("/v1/pdf", payload)
        except SporkApiError as exc:
            yield self.create_text_message(f"Error: {exc}")
            return

        yield self.create_json_message(data)
        out_url = data.get("url") or ""
        if out_url:
            yield self.create_text_message(f"PDF generated: {out_url}")
        else:
            yield self.create_text_message("PDF generated successfully.")
