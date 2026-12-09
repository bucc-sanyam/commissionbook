"""Refresh stored price snapshots for research stories. Called by the scheduler or an admin, never by page views."""
from __future__ import annotations

from datetime import datetime, time, timedelta, timezone
import math
from statistics import pstdev
from typing import Any, Optional

from portal.backend import analysis_repository as repo
from portal.backend.prices import fetch_stock_candles
from portal.backend.research_stories import STORIES
from stock_analysis.calculations.technicals import build_technical_snapshot

IST = timezone(timedelta(hours=5, minutes=30))
SESSION_CLOSE = time(15, 45)


def build_illustrative_outlook(snapshot: Optional[dict[str, Any]]) -> dict[str, Any]:
    """Zero-drift volatility scenarios, not a fitted forecasting model."""
    closes = (snapshot or {}).get("series", {}).get("close") or []
    if len(closes) < 11:
        return {"available": False, "reason": "At least 11 closing prices are needed. Scenarios appear after a market-data refresh provides enough history."}
    recent = closes[-21:]
    if any(not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0 for value in recent):
        return {"available": False, "reason": "The stored price history contains invalid closes. Refresh market data before using scenarios."}
    returns = [math.log(current / previous) for previous, current in zip(recent, recent[1:])]
    daily_sd = pstdev(returns)
    if daily_sd == 0:
        return {"available": False, "reason": "The recent history has no measured return variability, so it cannot produce useful scenario ranges."}
    horizon = 21
    scale = daily_sd * math.sqrt(horizon)
    anchor = recent[-1]
    average = sum(closes[-20:]) / 20 if len(closes) >= 20 else None
    rsi = snapshot.get("rsi14")
    valid_rsi = isinstance(rsi, (int, float)) and math.isfinite(rsi) and 0 <= rsi <= 100
    leaning = None
    reasons = []
    if average is not None and valid_rsi:
        above_average = anchor > average
        if above_average and rsi >= 55:
            leaning = "bull"
        elif anchor < average and rsi <= 45:
            leaning = "bear"
        else:
            leaning = "base"
        position = "above" if above_average else "below" if anchor < average else "at"
        reasons = [
            f"The close is {position} its 20-session average ({average:,.2f}).",
            f"RSI is {rsi:.0f}/100: " + ("positive momentum." if rsi >= 55 else "soft momentum." if rsi <= 45 else "balanced momentum."),
        ]
        if rsi >= 70 or rsi <= 30:
            reasons.append("Momentum is stretched; a reversal remains possible.")
    bands = []
    for case, label, low, high in (
        ("bull", "Bull", 1, 2), ("base", "Base", -1, 1), ("bear", "Bear", -2, -1),
    ):
        lower, upper = math.exp(low * scale), math.exp(high * scale)
        bands.append({
            "case": case, "label": label,
            "low": round(anchor * lower, 2), "high": round(anchor * upper, 2),
            "low_pct": (lower - 1) * 100, "high_pct": (upper - 1) * 100,
        })
    return {
        "available": True, "anchor": anchor, "date": snapshot["last"]["date"],
        "horizon": horizon, "observations": len(returns), "daily_sd_pct": daily_sd * 100,
        "bands": bands, "short_history": len(closes) < 60,
        "leaning": leaning, "leaning_reasons": reasons,
    }


def _complete_sessions(candles: list[dict[str, Any]], now: Optional[datetime] = None) -> list[dict[str, Any]]:
    """Drop today's candle while the Indian session is still open, so volume and close are final."""
    now = (now or datetime.now(timezone.utc)).astimezone(IST)
    if not candles or now.time() >= SESSION_CLOSE:
        return candles
    last_day = datetime.fromtimestamp(candles[-1]["time"], timezone.utc).astimezone(IST).date()
    return candles[:-1] if last_day == now.date() else candles


def refresh_market_snapshot(asset_id: str, *, now: Optional[datetime] = None) -> dict[str, Any]:
    story = STORIES.get(asset_id)
    if not story or not story.get("market"):
        raise ValueError(f"No market symbol is configured for {asset_id}.")
    market = story["market"]
    data = fetch_stock_candles(market["symbol"], range_str="1y", interval="1d")
    candles = _complete_sessions(data.get("candles") or [], now)
    if data.get("status") != "ok" or len(candles) < 2:
        raise ValueError(f"No usable price history for {market['symbol']}.")
    snapshot = build_technical_snapshot(candles, subject=market["subject"], unit=market["unit"])
    snapshot.update({
        "symbol": market["symbol"], "label": market["label"], "is_proxy": bool(market.get("is_proxy")),
        "source": "Yahoo Finance chart data (end of day)",
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
    })
    repo.save_market_snapshot(asset_id, snapshot)
    return snapshot
