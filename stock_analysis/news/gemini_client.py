"""Minimal Gemini Interactions transport; never send tools or log credentials."""
import json
import httpx

from .config import usable_key

INTERACTIONS_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
API_REVISION = "2026-05-20"


class GeminiError(Exception):
    def __init__(self, code, message=""):
        # Never include provider response text: it may contain request credentials.
        super().__init__(code)
        self.code = code


def generate_json(*, api_key, model, system_instruction, prompt, schema, timeout,
                  max_output_tokens=4096, thinking_level="low", client=None):
    api_key = api_key.strip() if isinstance(api_key, str) else ""
    if not usable_key(api_key):
        raise GeminiError("not_configured")
    body = {"model": model, "store": False, "system_instruction": system_instruction, "input": prompt,
            "generation_config": {"thinking_level": thinking_level, "max_output_tokens": max_output_tokens},
            "response_format": {"type": "text", "mime_type": "application/json", "schema": schema}}
    headers = {"x-goog-api-key": api_key, "Content-Type": "application/json", "Api-Revision": API_REVISION}
    owned = client is None
    client = client or httpx.Client()
    try:
        # Transport errors can quote request headers, so the error is raised outside the handler:
        # it then carries no __cause__ or __context__ that could hold the key.
        failure = None
        try:
            response = client.post(INTERACTIONS_URL, json=body, headers=headers, timeout=timeout, follow_redirects=False)
        except httpx.TimeoutException:
            failure = "timeout"
        except Exception:
            failure = "server"
        if failure:
            raise GeminiError(failure)
        if response.status_code in (401, 403):
            raise GeminiError("auth")
        if response.status_code == 429:
            raise GeminiError("rate_limited")
        if response.status_code >= 500:
            raise GeminiError("server")
        if not 200 <= response.status_code < 300:
            raise GeminiError("bad_request")
        try:
            data = response.json()
            if data.get("status") != "completed":
                raise GeminiError("incomplete")
            text = "".join(part.get("text", "") for step in data.get("steps", []) if step.get("type") == "model_output"
                           for part in step.get("content", []) if part.get("type") == "text")
            result = json.loads(text)
            if isinstance(result, dict):
                return result
        except (ValueError, TypeError, AttributeError):
            pass
        raise GeminiError("bad_json")
    finally:
        if owned:
            client.close()
