"""Configuration for the independently run news engine."""
import os
from dataclasses import dataclass, field


def usable_key(value):
    """A key is usable only as printable ASCII; anything else cannot go in an HTTP header safely."""
    return bool(value) and value.isascii() and value.isprintable()


def _number(environ, key, default, low, high, cast):
    try:
        value = cast(environ.get(key, default))
        return max(low, min(high, value))
    except (TypeError, ValueError, OverflowError):
        return default


@dataclass(frozen=True)
class BriefingConfig:
    api_key: str = field(default="", repr=False)
    model: str = "gemini-2.5-flash"
    timeout_seconds: float = 25.0
    max_assets_per_call: int = 8
    max_parallel_calls: int = 3
    window_hours: int = 36
    max_market_items: int = 30
    max_macro_items_per_call: int = 12
    max_items_per_asset: int = 8

    @classmethod
    def from_env(cls, environ=None):
        env = os.environ if environ is None else environ
        return cls(api_key=env.get("GEMINI_API_KEY", "").strip(), model=env.get("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash",
                   timeout_seconds=_number(env, "GEMINI_TIMEOUT_SECONDS", 25., 5., 55., float),
                   max_assets_per_call=_number(env, "BRIEFING_MAX_ASSETS_PER_CALL", 8, 1, 15, int),
                   max_parallel_calls=_number(env, "BRIEFING_MAX_PARALLEL_CALLS", 3, 1, 4, int))

    @property
    def enabled(self):
        return usable_key(self.api_key)
