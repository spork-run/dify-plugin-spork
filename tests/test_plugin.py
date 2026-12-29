from __future__ import annotations

import io
import json
import sys
import types
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Lightweight stub for dify_plugin so unit tests run cleanly even without dify_plugin installed locally.
if "dify_plugin" not in sys.modules:
    dify_mod = types.ModuleType("dify_plugin")
    entities_mod = types.ModuleType("dify_plugin.entities")
    tool_ent_mod = types.ModuleType("dify_plugin.entities.tool")
    errors_mod = types.ModuleType("dify_plugin.errors")
    tool_err_mod = types.ModuleType("dify_plugin.errors.tool")

    class ToolProviderCredentialValidationError(Exception):
        pass

    class ToolInvokeMessage(dict):
        pass

    class ToolProvider:
        pass

    class Tool:
        def __init__(self, api_key: str = "sk_test_123") -> None:
            self.runtime = types.SimpleNamespace(credentials={"api_key": api_key})

        def create_text_message(self, text: str) -> ToolInvokeMessage:
            return ToolInvokeMessage(type="text", text=text)

        def create_json_message(self, data: dict) -> ToolInvokeMessage:
            return ToolInvokeMessage(type="json", data=data)

    dify_mod.ToolProvider = ToolProvider  # type: ignore[attr-defined]
    dify_mod.Tool = Tool  # type: ignore[attr-defined]
    tool_ent_mod.ToolInvokeMessage = ToolInvokeMessage  # type: ignore[attr-defined]
    tool_err_mod.ToolProviderCredentialValidationError = ToolProviderCredentialValidationError  # type: ignore[attr-defined]
    sys.modules["dify_plugin"] = dify_mod
    sys.modules["dify_plugin.entities"] = entities_mod
    sys.modules["dify_plugin.entities.tool"] = tool_ent_mod
    sys.modules["dify_plugin.errors"] = errors_mod
    sys.modules["dify_plugin.errors.tool"] = tool_err_mod

from provider.spork import SporkProvider  # noqa: E402
from dify_plugin.errors.tool import ToolProviderCredentialValidationError  # noqa: E402
from tools._client import API_BASE_URL, SporkApiError, SporkClient  # noqa: E402
from tools.generate_image import GenerateImageTool  # noqa: E402
from tools.html_to_pdf import HtmlToPdfTool  # noqa: E402
from tools.remove_background import RemoveBackgroundTool  # noqa: E402
from tools.screenshot_website import ScreenshotWebsiteTool  # noqa: E402
from tools.transcribe_audio import TranscribeAudioTool  # noqa: E402
from tools.transform_image import TransformImageTool  # noqa: E402
from tools.url_to_json import UrlToJsonTool  # noqa: E402
from tools.url_to_markdown import UrlToMarkdownTool  # noqa: E402


class FakeResponse:
    def __init__(self, payload: dict) -> None:
        self._body = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._body

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *args: object) -> None:
        return None


class SporkDifyPluginTests(unittest.TestCase):
    def test_required_package_files_exist(self) -> None:
        for rel in (
            "manifest.yaml",
            "PRIVACY.md",
            "README.md",
            "LICENSE",
            "requirements.txt",
            "main.py",
            "_assets/icon.svg",
            "provider/spork.yaml",
            "provider/spork.py",
        ):
            self.assertTrue((ROOT / rel).is_file(), f"Missing required file: {rel}")

    def test_provider_validates_credentials_against_balance(self) -> None:
        provider = SporkProvider()
        with self.assertRaises(ToolProviderCredentialValidationError):
            provider._validate_credentials({"api_key": ""})

        captured: list[str] = []

        def fake_urlopen(req, timeout=60):
            captured.append(f"{req.get_method()} {req.full_url}")
            self.assertEqual(req.headers.get("Authorization"), "Bearer sk_live_abc")
            return FakeResponse({"balance": 500})

        with patch("urllib.request.urlopen", side_effect=fake_urlopen):
            provider._validate_credentials({"api_key": "sk_live_abc"})
        self.assertEqual(captured, [f"GET {API_BASE_URL}/v1/balance"])

    def test_client_sanitizes_401_and_402_without_leaking_key(self) -> None:
        secret = "sk_live_super_secret_token"
        client = SporkClient(secret)
        err = urllib.error.HTTPError(
            f"{API_BASE_URL}/v1/balance",
            401,
            "Unauthorized",
            hdrs=None,
            fp=io.BytesIO(b'{"error":"unauthorized"}'),
        )
        with patch("urllib.request.urlopen", side_effect=err):
            with self.assertRaises(SporkApiError) as ctx:
                client.verify_credentials()
        self.assertNotIn(secret, str(ctx.exception))
        self.assertIn("401", str(ctx.exception))

    def test_all_eight_tools_route_to_fixed_api_origin(self) -> None:
        cases = [
            (ScreenshotWebsiteTool(), {"url": "https://spork.run"}, "/v1/screenshot", {"url": "https://cdn.sporkrun.com/s.png"}),
            (UrlToMarkdownTool(), {"url": "https://spork.run"}, "/v1/markdown", {"markdown": "# Spork"}),
            (UrlToJsonTool(), {"url": "https://spork.run", "schema_json": '{"type":"object"}'}, "/v1/extract", {"data": {"ok": True}}),
            (HtmlToPdfTool(), {"html": "<h1>Hi</h1>"}, "/v1/pdf", {"url": "https://cdn.sporkrun.com/doc.pdf"}),
            (RemoveBackgroundTool(), {"image_url": "https://example.com/a.jpg"}, "/v1/bg-remove", {"url": "https://cdn.sporkrun.com/cut.png"}),
            (TransformImageTool(), {"image_url": "https://example.com/a.jpg", "width": 800}, "/v1/image", {"url": "https://cdn.sporkrun.com/out.webp"}),
            (TranscribeAudioTool(), {"audio_url": "https://example.com/a.mp3", "response_format": "srt"}, "/v1/transcribe", {"srt": "1\n00:00:00,000 --> 00:00:01,000\nHi"}),
            (GenerateImageTool(), {"prompt": "Minimal coffee mug"}, "/v1/image-generate", {"url": "https://cdn.sporkrun.com/img.png"}),
        ]

        for tool_inst, params, expected_path, resp_payload in cases:
            seen: list[tuple[str, str]] = []

            def fake_urlopen(req, timeout=60, _payload=resp_payload):
                seen.append((req.get_method(), req.full_url))
                self.assertTrue(req.headers.get("Idempotency-key"))
                return FakeResponse(_payload)

            with patch("urllib.request.urlopen", side_effect=fake_urlopen):
                msgs = list(tool_inst._invoke(params))

            self.assertEqual(seen, [("POST", f"{API_BASE_URL}{expected_path}")])
            self.assertEqual(len(msgs), 2)
            self.assertEqual(msgs[0]["type"], "json")
            self.assertEqual(msgs[1]["type"], "text")

    def test_validation_rejects_missing_inputs_without_network(self) -> None:
        with patch("urllib.request.urlopen") as mock_open:
            msgs = list(ScreenshotWebsiteTool()._invoke({}))
            self.assertIn("Error:", msgs[0]["text"])
            msgs2 = list(UrlToJsonTool()._invoke({"url": "https://spork.run", "schema_json": "not-json"}))
            self.assertIn("Error:", msgs2[0]["text"])
            msgs3 = list(HtmlToPdfTool()._invoke({}))
            self.assertIn("Error:", msgs3[0]["text"])
            mock_open.assert_not_called()


if __name__ == "__main__":
    unittest.main()
