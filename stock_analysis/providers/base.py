"""Provider adapter interfaces and fixture-backed fallback."""
from __future__ import annotations

from typing import Any, Protocol

from stock_analysis.fixtures import PILOT_ASSETS, PILOT_EVIDENCE, PILOT_QUOTES, PILOT_SERIES


class MarketDataProvider(Protocol):
    name: str

    def fetch_quotes(self, asset_id: str, limit: int = 30) -> dict[str, Any]: ...


class FixtureProvider:
    name = "fixture"

    def fetch_quotes(self, asset_id: str, limit: int = 30) -> dict[str, Any]:
        asset = PILOT_ASSETS.get(asset_id)
        if not asset:
            return {"status": "not_found", "quotes": [], "coverage": "none"}
        series = PILOT_SERIES.get(asset_id, [])
        primary = series[0] if series else None
        quotes = PILOT_QUOTES.get(primary.series_id, [])[-limit:] if primary else []
        return {
            "status": "ok",
            "provider": self.name,
            "is_fixture": True,
            "quotes": [q.to_dict() for q in quotes],
            "coverage": f"{len(quotes)} fixture sessions",
        }
