from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools._client import SporkApiError, SporkClient, validate_public_http_url


class TranscribeAudioTool(Tool):
    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        try:
            audio_url = validate_public_http_url(tool_parameters.get("audio_url"), "audio_url")
            response_format = tool_parameters.get("response_format") or "json"
            payload: dict[str, Any] = {
                "audio_url": audio_url,
                "response_format": response_format,
                "task": tool_parameters.get("task") or "transcribe",
                "language": (tool_parameters.get("language") or "").strip() or None,
            }
            if response_format == "json":
                payload["timestamps"] = "segment"
            client = SporkClient(self.runtime.credentials.get("api_key", ""))
            data = client.post_tool("/v1/transcribe", payload)
        except SporkApiError as exc:
            yield self.create_text_message(f"Error: {exc}")
            return

        yield self.create_json_message(data)
        if response_format == "srt" and data.get("srt"):
            yield self.create_text_message(str(data["srt"]))
        elif response_format == "vtt" and data.get("vtt"):
            yield self.create_text_message(str(data["vtt"]))
        else:
            yield self.create_text_message(str(data.get("text") or ""))
