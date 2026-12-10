import json
import traceback
import unittest

import httpx

from stock_analysis.news.config import BriefingConfig
from stock_analysis.news.gemini_client import GeminiError, INTERACTIONS_URL, generate_json


class GeminiClientTests(unittest.TestCase):
    def call(self, handler):
        with httpx.Client(transport=httpx.MockTransport(handler)) as client:
            return generate_json(api_key="secret-test-key", model="test", system_instruction="rules", prompt="input",
                                 schema={"type": "object"}, timeout=5, client=client)

    def test_request_and_response(self):
        def handler(request):
            self.assertEqual(str(request.url), INTERACTIONS_URL)
            self.assertEqual(request.headers["x-goog-api-key"], "secret-test-key")
            self.assertIn("api-revision", request.headers)
            body = json.loads(request.content)
            self.assertFalse(body["store"])
            self.assertEqual(body["response_format"]["mime_type"], "application/json")
            self.assertNotIn("temperature", body["generation_config"])
            self.assertNotIn("tools", body)
            return httpx.Response(200, json={"status": "completed", "steps": [{"type": "model_output", "content": [{"type": "text", "text": '{"ok":true}'}]}]})
        self.assertEqual(self.call(handler), {"ok": True})

    def test_errors_hide_key(self):
        for status, body, code in [(401, {}, "auth"), (429, {}, "rate_limited"), (500, {}, "server"),
                                   (200, {"status": "incomplete"}, "incomplete"),
                                   (200, {"status": "completed", "steps": []}, "bad_json")]:
            with self.subTest(code=code), self.assertRaises(GeminiError) as caught:
                self.call(lambda r: httpx.Response(status, json=body))
            self.assertEqual(caught.exception.code, code)
            self.assertNotIn("secret-test-key", str(caught.exception))

    def test_key_is_trimmed_and_schema_is_sent(self):
        seen = {}

        def handler(request):
            seen["key"] = request.headers["x-goog-api-key"]
            seen["schema"] = json.loads(request.content)["response_format"]["schema"]
            return httpx.Response(200, json={"status": "completed", "steps": [{"type": "model_output", "content": [{"type": "text", "text": "{}"}]}]})
        schema = {"type": "object", "required": ["assets"]}
        with httpx.Client(transport=httpx.MockTransport(handler)) as client:
            generate_json(api_key="secret-test-key\n", model="test", system_instruction="rules", prompt="input",
                          schema=schema, timeout=5, client=client)
        self.assertEqual(seen, {"key": "secret-test-key", "schema": schema})

    def test_unusable_keys_are_not_configured(self):
        for key in ("", "   ", "secret\u00a0key", "secret\tkey", None):
            with self.subTest(key=repr(key)), self.assertRaises(GeminiError) as caught:
                generate_json(api_key=key, model="test", system_instruction="rules", prompt="input",
                              schema={"type": "object"}, timeout=5)
            self.assertEqual(caught.exception.code, "not_configured")

    def test_transport_errors_carry_no_exception_chain(self):
        def handler(request):
            raise httpx.ConnectError(f"refused, header {request.headers['x-goog-api-key']}", request=request)
        with self.assertRaises(GeminiError) as caught:
            self.call(handler)
        self.assertEqual(caught.exception.code, "server")
        self.assertIsNone(caught.exception.__cause__)
        self.assertIsNone(caught.exception.__context__)
        self.assertNotIn("secret-test-key", "".join(traceback.format_exception(caught.exception)))

    def test_config_trims_and_hides_key(self):
        config = BriefingConfig.from_env({"GEMINI_API_KEY": " secret-test-key\n"})
        self.assertEqual(config.api_key, "secret-test-key")
        self.assertTrue(config.enabled)
        self.assertNotIn("secret-test-key", repr(config))
        self.assertFalse(BriefingConfig(api_key="secret\u00a0key").enabled)
