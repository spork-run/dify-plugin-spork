from __future__ import annotations

import json
from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools._client import SporkApiError, SporkClient, validate_public_http_url


class UrlToJsonTool(Tool):
    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        raw_schema = (tool_parameters.get("schema_json") or "").strip()
        try:
            schema = json.loads(raw_schema)
        except json.JSONDecodeError as exc:
            yield self.create_text_message(f"Error: schema_json must be valid JSON: {exc}")
            return
        if not isinstance(schema, dict):
            yield self.create_text_message("Error: schema_json must be a JSON object.")
            return

        try:
            url = validate_public_http_url(tool_parameters.get("url"), "url")
            payload: dict[str, Any] = {
                "url": url,
                "schema": schema,
                "instructions": (tool_parameters.get("instructions") or "").strip() or None,
            }
            client = SporkClient(self.runtime.credentials.get("api_key", ""))
            data = client.post_tool("/v1/extract", payload)
        except SporkApiError as exc:
            yield self.create_text_message(f"Error: {exc}")
            return

        yield self.create_json_message(data)
        extracted = data.get("data")
        yield self.create_text_message(json.dumps(extracted, indent=2, ensure_ascii=False))
