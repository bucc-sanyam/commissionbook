"""Deterministic technical indicators and plain-language descriptions.

Pure functions: no network, no Flask. Input candles are dicts with
``time`` (unix seconds), ``open``, ``high``, ``low``, ``close`` and optional
``volume``. Sentences describe observed data only; they never predict.
"""
from __future__ import annotations

import math
from datetime import datetime, timezone
from statistics import pstdev
from typing import Any, Optional

TRADING_DAYS = {"1w": 5, "1m": 21, "3m": 63, "6m": 126, "1y": 252}
SHORT_HISTORY_SESSIONS = 60


def sma(values: list[float], window: int) -> list[Optional[float]]:
    out: list[Optional[float]] = []
    running = 0.0
    for i, value in enumerate(values):
        running += value
        if i >= window:
            running -= values[i - window]
        out.append(round(running / window, 4) if i >= window - 1 else None)
    return out


def rsi_series(closes: list[float], period: int = 14) -> list[Optional[float]]:
    """Wilder RSI, matching compute_rsi() in metrics.py for the final value."""
    out: list[Optional[float]] = [None] * len(closes)
    if len(closes) < period + 1:
        return out
    deltas = [closes[i] - closes[i - 1] for i in range(1, len(closes))]
    gain = sum(max(d, 0.0) for d in deltas[:period]) / period
    loss = sum(abs(min(d, 0.0)) for d in deltas[:period]) / period

    def value(g: float, l: float) -> float:
        return 100.0 if l == 0 else round(100.0 - 100.0 / (1.0 + g / l), 2)

    out[period] = value(gain, loss)
    for i, d in enumerate(deltas[period:], start=period + 1):
        gain = (gain * (period - 1) + max(d, 0.0)) / period
        loss = (loss * (period - 1) + abs(min(d, 0.0))) / period
        out[i] = value(gain, loss)
    return out


def atr_series(candles: list[dict[str, Any]], period: int = 14) -> list[Optional[float]]:
    out: list[Optional[float]] = [None] * len(candles)
    if len(candles) < period + 1:
        return out
    ranges = []
    for i in range(1, len(candles)):
        c, p = candles[i], candles[i - 1]["close"]
        ranges.append(max(c["high"] - c["low"], abs(c["high"] - p), abs(c["low"] - p)))
    atr = sum(ranges[:period]) / period
    out[period] = round(atr, 4)
    for i, tr in enumerate(ranges[period:], start=period + 1):
        atr = (atr * (period - 1) + tr) / period
        out[i] = round(atr, 4)
    return out


def max_drawdown(closes: list[float]) -> dict[str, Any]:
    peak_i, best = 0, (0.0, 0, 0)
    for i, value in enumerate(closes):
        if value > closes[peak_i]:
            peak_i = i
        dd = (value - closes[peak_i]) / closes[peak_i]
        if dd < best[0]:
            best = (dd, peak_i, i)
    return {"pct": round(best[0] * 100, 2), "peak_index": best[1], "trough_index": best[2]}


def _date(ts: int) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).date().isoformat()


def _human(ts: int) -> str:
    d = datetime.fromtimestamp(ts, timezone.utc).date()
    return f"{d.day} {d.strftime('%b %Y')}"


def _pct(new: float, old: float) -> Optional[float]:
    return round((new - old) / old * 100, 2) if old else None


def _money(value: float) -> str:
    return f"₹{value:,.2f}"


def _signed(value: float) -> str:
    return f"{value:+.1f}%"


def rsi_zone(value: Optional[float]) -> Optional[str]:
    if value is None:
        return None
    if value >= 70:
        return "stretched_up"
    if value >= 55:
        return "positive"
    if value > 45:
        return "neutral"
    if value > 30:
        return "soft"
    return "stretched_down"


def build_technical_snapshot(candles: list[dict[str, Any]], *, subject: str, unit: str = "₹ / share") -> dict[str, Any]:
    rows = sorted((c for c in candles if c.get("close", 0) > 0), key=lambda c: c["time"])
    n = len(rows)
    if n < 2:
        return {"status": "unavailable", "sessions": n, "narrative": [], "limitations": ["No usable price history."]}
    closes = [float(c["close"]) for c in rows]
    times = [int(c["time"]) for c in rows]
    volumes = [c.get("volume") or 0 for c in rows]
    s20, s50, s200 = sma(closes, 20), sma(closes, 50), sma(closes, 200)
    rsi = rsi_series(closes)
    atr = atr_series(rows)
    last, first = closes[-1], closes[0]
    hi_i = max(range(n), key=lambda i: closes[i])
    lo_i = min(range(n), key=lambda i: closes[i])
    dd = max_drawdown(closes)
    returns = {k: (_pct(last, closes[-1 - d]) if n > d else None) for k, d in TRADING_DAYS.items()}
    returns["since_start"] = _pct(last, first)
    log_returns = [math.log(closes[i] / closes[i - 1]) for i in range(max(1, n - 20), n)]
    daily_sd = round(pstdev(log_returns) * 100, 2) if len(log_returns) >= 10 else None
    avg_vol_20 = sum(volumes[-21:-1]) / 20 if n >= 21 and all(volumes[-21:-1]) else None
    volume_ratio = round(volumes[-1] / avg_vol_20, 2) if avg_vol_20 and volumes[-1] else None
    window = closes[-20:]

    if s50[-1] is not None and s20[-1] is not None:
        if last > s20[-1] > s50[-1]:
            trend = "uptrend"
        elif last < s20[-1] < s50[-1]:
            trend = "downtrend"
        else:
            trend = "mixed"
    elif s20[-1] is not None:
        trend = "short_up" if last > s20[-1] else "short_down"
    else:
        trend = "too_short"

    story: list[dict[str, str]] = []
    limitations: list[str] = []
    story.append({"id": "journey", "title": "The journey so far",
                  "text": f"{subject} closed at {_money(first)} on {_human(times[0])} and at {_money(last)} on "
                          f"{_human(times[-1])}, a change of {_signed(returns['since_start'])} over {n} trading sessions."})
    if n < SHORT_HISTORY_SESSIONS:
        limitations.append(f"Only {n} sessions of history are available. Long-window measures such as the 50- and "
                           "200-day averages need more data, and prices soon after a listing can swing widely while a "
                           "market price is being discovered.")
    if dd["pct"] < 0:
        story.append({"id": "drawdown", "title": "The bumpiest stretch",
                      "text": f"The deepest fall from a high was {dd['pct']:.1f}%, from {_money(closes[dd['peak_index']])} on "
                              f"{_human(times[dd['peak_index']])} to {_money(closes[dd['trough_index']])} on "
                              f"{_human(times[dd['trough_index']])}."})
    from_high = _pct(last, closes[hi_i])
    story.append({"id": "range", "title": "Where the price sits in its range",
                  "text": (f"The latest close is the highest close in this history ({_money(last)})." if hi_i == n - 1 else
                           f"The latest close is {abs(from_high):.1f}% below the highest close of {_money(closes[hi_i])} "
                           f"({_human(times[hi_i])}) and {_pct(last, closes[lo_i]):.1f}% above the lowest close of "
                           f"{_money(closes[lo_i])} ({_human(times[lo_i])}).")})
    trend_text = {
        "uptrend": f"The price is above its 20-day average ({_money(s20[-1] or 0)}), which is above its 50-day average "
                   f"({_money(s50[-1] or 0)}). Analysts usually describe that arrangement as an uptrend.",
        "downtrend": f"The price is below its 20-day average ({_money(s20[-1] or 0)}), which is below its 50-day average "
                     f"({_money(s50[-1] or 0)}). Analysts usually describe that arrangement as a downtrend.",
        "mixed": f"The price, its 20-day average ({_money(s20[-1] or 0)}) and its 50-day average ({_money(s50[-1] or 0)}) "
                 "point in different directions, so the trend is mixed.",
        "short_up": f"The price is above its 20-day average ({_money(s20[-1] or 0)}). There is not yet enough history for a 50-day average.",
        "short_down": f"The price is below its 20-day average ({_money(s20[-1] or 0)}). There is not yet enough history for a 50-day average.",
        "too_short": "There are fewer than 20 sessions, so even a 20-day average is not available yet.",
    }[trend]
    story.append({"id": "trend", "title": "Trend", "text": trend_text})
    zone = rsi_zone(rsi[-1])
    if zone:
        meaning = {
            "stretched_up": "Recent gains have been much larger than recent losses. Traders often call this overbought, but strong trends can stay here for weeks.",
            "positive": "Recent gains have outweighed recent losses.",
            "neutral": "Recent gains and losses have been roughly balanced.",
            "soft": "Recent losses have outweighed recent gains.",
            "stretched_down": "Recent losses have been much larger than recent gains. Traders often call this oversold, but weak trends can stay here for weeks.",
        }[zone]
        story.append({"id": "momentum", "title": "Momentum (RSI 14)", "text": f"RSI is {rsi[-1]:.0f} out of 100. {meaning}"})
    else:
        limitations.append("RSI needs at least 15 sessions.")
    if daily_sd is not None:
        story.append({"id": "volatility", "title": "How much it moves",
                      "text": f"Over the last 20 sessions, a typical daily move was about ±{daily_sd:.1f}%."})
    if volume_ratio is not None:
        story.append({"id": "volume", "title": "Trading activity",
                      "text": f"The latest session traded {volume_ratio:.1f}× its average volume of the previous 20 sessions."})
    story.append({"id": "recent_range", "title": "Recent range",
                  "text": f"In the last {len(window)} sessions, closes ranged from {_money(min(window))} to {_money(max(window))}."})
    limitations.append("These measures describe past prices. They do not forecast the next move and work best alongside the business story.")
    return {
        "status": "ok" if n >= SHORT_HISTORY_SESSIONS else "limited",
        "subject": subject, "unit": unit, "sessions": n,
        "first": {"date": _date(times[0]), "close": first}, "last": {"date": _date(times[-1]), "close": last},
        "high": {"date": _date(times[hi_i]), "close": closes[hi_i]}, "low": {"date": _date(times[lo_i]), "close": closes[lo_i]},
        "returns": returns, "max_drawdown": dd["pct"], "trend": trend, "rsi14": rsi[-1], "rsi_zone": zone,
        "sma20": s20[-1], "sma50": s50[-1], "sma200": s200[-1], "daily_move_pct": daily_sd,
        "atr14": atr[-1], "volume_ratio_20d": volume_ratio,
        "series": {"time": times, "open": [c["open"] for c in rows], "high": [c["high"] for c in rows],
                   "low": [c["low"] for c in rows], "close": closes, "volume": volumes,
                   "sma20": s20, "sma50": s50, "sma200": s200, "rsi14": rsi},
        "narrative": story, "limitations": limitations,
    }
