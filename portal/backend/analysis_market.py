"""Refresh stored price snapshots for research stories. Called by the scheduler or an admin, never by page views."""
from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone
import httpx
import math
import os
import re
import time as _time
from statistics import pstdev
from typing import Any, Optional

from portal.backend import analysis_repository as repo
from portal.backend.prices import fetch_index_chart, fetch_stock_candles
from portal.backend.research_stories import STORIES
from stock_analysis.calculations.technicals import build_technical_snapshot

IST = timezone(timedelta(hours=5, minutes=30))
SESSION_CLOSE = time(15, 45)

FEED_SYMBOL_RE = re.compile(r"^[A-Z0-9][A-Z0-9&-]{0,31}\.(NS|BO)$")
_VENUE_SUFFIX = {"NSE": "NS", "BSE": "BO"}
YAHOO_EOD_SOURCE = "Yahoo Finance chart data (end of day)"


def source_url_for_symbol(symbol: Optional[str]) -> Optional[str]:
    if not symbol:
        return None
    from urllib.parse import quote
    return f"https://finance.yahoo.com/quote/{quote(symbol, safe='')}/history/"


def _fmt_snap_close(snap: Optional[dict]) -> Optional[str]:
    if not snap or not snap.get("last"):
        return None
    last = snap["last"]
    close = last.get("close")
    day = last.get("date")
    if close is None:
        return None
    return f"₹{close:,.2f}" + (f" ({day})" if day else "")


def build_market_diff(old_snap: Optional[dict], new_snap: dict, *, label: str = "") -> list[dict[str, Any]]:
    """Return git-style field diffs between an existing live snapshot and a staged snapshot."""
    old_o = build_illustrative_outlook(old_snap) if old_snap else None
    new_o = build_illustrative_outlook(new_snap)
    is_index = new_snap.get("kind") == "index"
    rows = [
        ("Latest close", _fmt_snap_close(old_snap), _fmt_snap_close(new_snap)),
        ("Sessions", str(old_snap.get("sessions")) if old_snap and old_snap.get("sessions") is not None else None,
         str(new_snap.get("sessions")) if new_snap.get("sessions") is not None else None),
    ]
    if is_index:
        old_chg = f"{old_snap['change_pct']:+.2f}%" if old_snap and old_snap.get("change_pct") is not None else None
        new_chg = f"{new_snap['change_pct']:+.2f}%" if new_snap.get("change_pct") is not None else None
        old_q = old_snap.get("quote") if old_snap else None
        new_q = new_snap.get("quote")
        rows.extend([
            ("Day change", old_chg, new_chg),
            ("Intraday quote", f"₹{old_q['price']:,.2f} ({old_q['time_ist']} IST)" if old_q else None,
             f"₹{new_q['price']:,.2f} ({new_q['time_ist']} IST)" if new_q else None),
        ])
    else:
        rows.extend([
            ("Trend", old_snap.get("trend") if old_snap else None, new_snap.get("trend")),
            ("RSI (14)", f"{old_snap['rsi14']:.1f}" if old_snap and old_snap.get("rsi14") is not None else None,
             f"{new_snap['rsi14']:.1f}" if new_snap.get("rsi14") is not None else None),
            ("20-day avg", f"₹{old_snap['sma20']:,.2f}" if old_snap and old_snap.get("sma20") is not None else None,
             f"₹{new_snap['sma20']:,.2f}" if new_snap.get("sma20") is not None else None),
            ("Outlook leaning", (old_o or {}).get("leaning") if old_o and old_o.get("available") else None,
             new_o.get("leaning") if new_o.get("available") else None),
        ])
    return [
        {"field": field, "old": old_val, "new": new_val, "changed": old_val != new_val}
        for field, old_val, new_val in rows
    ]

INDEX_FEEDS = {
    "idx_nifty50":   {"symbol": "^NSEI",    "label": "Nifty 50",   "subject": "Nifty 50 index",   "unit": "index points"},
    "idx_banknifty": {"symbol": "^NSEBANK", "label": "Bank Nifty", "subject": "Nifty Bank index", "unit": "index points"},
}
MARKET_OPEN, MARKET_CLOSE = time(9, 15), time(15, 30)
_QUOTE_FRESH_SECONDS = 30 * 60


def equity_session(day: date) -> bool:
    holidays = {key.strip() for key in os.environ.get("RESEARCH_EXCHANGE_HOLIDAYS", "").split(",")}
    special = {key.strip() for key in os.environ.get("RESEARCH_SPECIAL_SESSIONS", "").split(",")}
    return day.isoformat() in special or (day.weekday() < 5 and day.isoformat() not in holidays)


def derive_feed_symbol(listing: Optional[str]) -> Optional[str]:
    """'NSE: BLSPOLY' -> 'BLSPOLY.NS'; 'BSE: 543210' -> '543210.BO'; anything else -> None."""
    venue, sep, symbol = (listing or "").partition(":")
    suffix = _VENUE_SUFFIX.get(venue.strip().upper()) if sep else None
    candidate = f"{symbol.strip().upper()}.{suffix}" if suffix else ""
    return candidate if FEED_SYMBOL_RE.match(candidate) else None


def market_config_for(asset_id: str, story: Optional[dict] = None) -> Optional[dict]:
    """Return {symbol, label, unit, subject, is_proxy, proxy_note, origin} or None. `story` is a normalised payload."""
    curated = STORIES.get(asset_id)
    if curated and curated.get("market"):
        atype = curated.get("asset_type") or ("commodity" if asset_id.startswith("cmd_") else "equity")
        return {**curated["market"], "origin": "curated", "asset_type": atype}
    if story is None:
        imported = repo.get_imported_story(asset_id, include_drafts=True)
        story = (imported or {}).get("story")
    if not story:
        return None
    tracking = story.get("tracking") if story.get("format") == "v2" else None
    if tracking is not None:                       # explicit choice, including price_feed: null
        feed = tracking.get("price_feed")
        if feed:
            return {"symbol": feed["symbol"], "label": feed["label"], "unit": feed["unit"],
                    "is_proxy": bool(feed["is_proxy"]), "proxy_note": feed.get("proxy_note"),
                    "subject": feed["label"] if feed["is_proxy"] else story["stock_name"],
                    "origin": "tracking", "asset_type": story.get("asset_type", "equity")}
        if asset_id != "silver":
            return None
    if story.get("format") == "v2" and story.get("asset_type") == "equity" and story.get("currency") == "INR":
        symbol = derive_feed_symbol(story.get("listing"))
        if symbol:
            return {"symbol": symbol, "label": story["listing"], "unit": "\u20b9 / share", "is_proxy": False,
                    "proxy_note": None, "subject": story["stock_name"], "origin": "derived", "asset_type": "equity"}
    if asset_id == "silver" and story.get("asset_type") == "commodity" and story.get("currency") == "INR":
        return {
            "symbol": "SILVERBEES.NS",
            "label": "NSE: SILVERBEES (proxy)",
            "unit": "\u20b9 / ETF unit",
            "is_proxy": True,
            "proxy_note": "Nippon India Silver ETF (SILVERBEES) stands in for the Indian silver price until MCX data is connected. Its units, costs and trading hours differ from MCX Silver futures.",
            "subject": "Silver ETF proxy (SILVERBEES)",
            "origin": "tracking",
            "asset_type": "commodity",
        }
    return None                                    # other commodities are never guessed


def _build_monthly_hero_series(symbol: str) -> Optional[dict]:
    try:
        monthly = fetch_stock_candles(symbol, range_str="20y", interval="1mo")
    except Exception:
        return None
    if monthly.get("status") != "ok":
        return None
    seen: dict[int, dict] = {}
    for c in monthly.get("candles") or []:
        t, close = c.get("time"), c.get("close")
        if isinstance(t, int) and isinstance(close, (int, float)) and math.isfinite(close) and close > 0:
            seen[t] = {"time": t, "close": round(float(close), 2)}
    bars = [seen[t] for t in sorted(seen)]
    if len(bars) < 2:
        return None
    since_start = round((bars[-1]["close"] / bars[0]["close"] - 1) * 100, 2)
    return {
        "series": {"time": [b["time"] for b in bars], "close": [b["close"] for b in bars]},
        "first": {"date": _ist_date(bars[0]["time"]), "close": bars[0]["close"]},
        "last": {"date": _ist_date(bars[-1]["time"]), "close": bars[-1]["close"]},
        "sessions": len(bars),
        "frequency": "monthly",
        "returns": {"since_start": since_start},
    }


def build_feed_snapshot(config: dict, *, now: Optional[datetime] = None) -> dict:
    data = fetch_stock_candles(config["symbol"], range_str="1y", interval="1d")
    candles = _complete_sessions(data.get("candles") or [], now)
    if data.get("status") != "ok" or len(candles) < 2:
        raise ValueError(f"No usable price history for {config['symbol']}.")
    snapshot = build_technical_snapshot(candles, subject=config["subject"], unit=config["unit"])
    snapshot.update({
        "symbol": config["symbol"], "label": config["label"], "is_proxy": bool(config.get("is_proxy")),
        "proxy_note": config.get("proxy_note"), "origin": config["origin"],
        "source_kind": "feed", "frequency": "daily",
        "source": YAHOO_EOD_SOURCE, "retrieved_at": datetime.now(timezone.utc).isoformat(),
    })
    if config.get("asset_type") == "commodity":
        hero = _build_monthly_hero_series(config["symbol"])
        if hero:
            snapshot["hero_series"] = hero
    return snapshot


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
    """Keep one bar per IST date and drop today's bars while the session is open, so closes are final."""
    now = (now or datetime.now(timezone.utc)).astimezone(IST)
    by_day: dict = {}
    for candle in candles:
        stamp, close = candle.get("time"), candle.get("close")
        if type(stamp) is not int or type(close) not in (int, float) or not math.isfinite(close) or close <= 0:
            continue
        if not 0 < stamp <= now.timestamp():
            continue
        day = datetime.fromtimestamp(stamp, timezone.utc).astimezone(IST).date()
        if day not in by_day or stamp >= by_day[day]["time"]:
            by_day[day] = candle
    if now.time() < SESSION_CLOSE or not equity_session(now.date()):
        by_day.pop(now.date(), None)
    return [by_day[day] for day in sorted(by_day)]


def refresh_market_snapshot(asset_id: str, *, now: Optional[datetime] = None, story: Optional[dict] = None) -> dict[str, Any]:
    config = market_config_for(asset_id, story)
    if not config:
        raise ValueError(f"No market symbol is configured for {asset_id}.")
    snapshot = build_feed_snapshot(config, now=now)
    repo.save_market_snapshot(asset_id, snapshot)
    return snapshot


def stage_market_snapshot(asset_id: str, *, now: Optional[datetime] = None, story: Optional[dict] = None) -> dict[str, Any]:
    config = market_config_for(asset_id, story)
    if not config:
        raise ValueError(f"No market symbol is configured for {asset_id}.")
    snapshot = build_feed_snapshot(config, now=now)
    old_snap = repo.get_market_snapshot(asset_id)
    diff = build_market_diff(old_snap, snapshot, label=config.get("label") or asset_id)
    repo.stage_market_snapshot(
        asset_id,
        asset_name=config.get("subject") or asset_id,
        symbol=config["symbol"],
        source_label=snapshot.get("source") or YAHOO_EOD_SOURCE,
        source_url=source_url_for_symbol(config["symbol"]),
        snapshot=snapshot,
        diff=diff,
    )
    return snapshot


def _run_market_batch(asset_ids, *, deadline: float, fn) -> dict:
    """Run fn(asset_id) one asset at a time and stop starting new work after `deadline`."""
    out = {"refreshed": [], "failed": [], "skipped": [], "remaining": []}
    for asset_id in asset_ids:
        if _time.monotonic() >= deadline:
            out["remaining"].append(asset_id)
            continue
        if not market_config_for(asset_id):
            out["skipped"].append(asset_id)
            continue
        try:
            fn(asset_id)
            out["refreshed"].append(asset_id)
        except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError):   # includes odd provider payloads
            out["failed"].append(asset_id)
    return out


def refresh_all_market_snapshots(asset_ids, *, deadline: float, now=None) -> dict:
    """Refresh one asset at a time and stop starting new work after `deadline` (a time.monotonic() value)."""
    return _run_market_batch(asset_ids, deadline=deadline, fn=lambda aid: refresh_market_snapshot(aid, now=now))


def stage_all_market_snapshots(asset_ids, *, deadline: float, now=None) -> dict:
    """Stage market snapshot updates for admin HITL review."""
    return _run_market_batch(asset_ids, deadline=deadline, fn=lambda aid: stage_market_snapshot(aid, now=now))


def _ist_date(ts: int) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).astimezone(IST).date().isoformat()


def _pct(closes: list[float], sessions: int) -> Optional[float]:
    if len(closes) > sessions and closes[-1 - sessions] > 0:
        return round((closes[-1] / closes[-1 - sessions] - 1) * 100, 2)
    return None


def _intraday_quote(quote: Optional[dict], last_complete: dict, now: datetime) -> Optional[dict]:
    """Return a same-day intraday level (measured against the last complete close), or None."""
    if not quote or type(quote.get("price")) not in (int, float) or type(quote.get("time")) is not int:
        return None
    price = float(quote["price"])
    if not 0 < price < 1e7:
        return None
    quote_dt = datetime.fromtimestamp(quote["time"], timezone.utc).astimezone(IST)
    now_ist = now.astimezone(IST)
    last_date = datetime.fromtimestamp(last_complete["time"], timezone.utc).astimezone(IST).date()
    if quote_dt.date() != now_ist.date():
        return None                       # the quote is not from today (IST)
    if not (MARKET_OPEN <= quote_dt.time() < MARKET_CLOSE):
        return None                       # outside 09:15–15:30 IST
    if quote_dt > now_ist:
        return None                       # a future timestamp is unusable
    if (now_ist - quote_dt).total_seconds() >= _QUOTE_FRESH_SECONDS:
        return None
    if last_date >= now_ist.date():
        return None                       # today already has a complete close; the quote would duplicate it
    change_pct = (price / float(last_complete["close"]) - 1) * 100 if last_complete.get("close") else None
    return {
        "price": round(price, 2),
        "time_ist": quote_dt.strftime("%H:%M"),
        "date": quote_dt.date().isoformat(),
        "observed_at": quote_dt.isoformat(),
        "change_pct_vs_close": round(change_pct, 2) if change_pct is not None else None,
    }


def tracked_stock_observation(data: dict, now: datetime) -> Optional[dict]:
    """Pick the latest valid trade or completed session for the Call Tracker."""
    now = now.astimezone(IST)
    closes = _complete_sessions(data.get("candles") or (), now)
    last = closes[-1] if closes else {}
    close_date = _ist_date(last["time"]) if last else ""
    today = now.date().isoformat()
    quote = data.get("quote") or {}
    price, stamp = quote.get("price"), quote.get("time")
    if type(price) in (int, float) and 0 < price < 1e7 and type(stamp) is int and 0 < stamp <= now.timestamp():
        traded = datetime.fromtimestamp(stamp, IST)
        if equity_session(traded.date()) and MARKET_OPEN <= traded.time() <= SESSION_CLOSE:
            trade_date = traded.date().isoformat()
            if close_date < trade_date:
                return {"price": round(price, 2), "date": trade_date, "time": traded.strftime("%H:%M IST"),
                        "label": "Intraday price" if trade_date == today and now.time() < MARKET_CLOSE
                        and (now - traded).total_seconds() < _QUOTE_FRESH_SECONDS else "Last reported trade"}
    if last:
        return {"price": last["close"], "date": close_date, "label": "Latest close"}
    return None


def build_index_snapshot(index_id: str, data: dict, *, now: Optional[datetime] = None) -> dict:
    """Build the compact index card payload from one fetch_index_chart result."""
    candles = _complete_sessions(data.get("candles") or [], now)
    if len(candles) < 2:
        raise ValueError(f"No usable index history for {INDEX_FEEDS[index_id]['symbol']}.")
    closes = [c["close"] for c in candles]
    last, prev = candles[-1], candles[-2]
    return {
        "kind": "index", "index_id": index_id, **INDEX_FEEDS[index_id],
        "last": {"date": _ist_date(last["time"]), "close": last["close"]},
        "previous": {"date": _ist_date(prev["time"]), "close": prev["close"]},
        "change": round(last["close"] - prev["close"], 2),
        "change_pct": round((last["close"] / prev["close"] - 1) * 100, 2),
        "returns": {"1m": _pct(closes, 21), "1y": _pct(closes, 240),
                    "since_start": round((closes[-1] / closes[0] - 1) * 100, 2)},
        "high_52w": max(closes), "low_52w": min(closes), "sessions": len(candles),
        "series": {"close": closes[-60:]},
        "quote": _intraday_quote(data.get("quote"), last, (now or datetime.now(timezone.utc))),
        "source": data.get("source", "Yahoo Finance chart data"),
        "retrieved_at": (now or datetime.now(timezone.utc)).astimezone(timezone.utc).isoformat(),
    }


def refresh_index_snapshots(*, now: Optional[datetime] = None, stage: bool = False) -> dict:
    """Fetch every allow-listed index and store (or stage) a snapshot under its idx_ id."""
    out = {"refreshed": [], "failed": []}
    for index_id in INDEX_FEEDS:
        try:
            data = fetch_index_chart(INDEX_FEEDS[index_id]["symbol"], range_str="1y", interval="1d")
            if data.get("status") != "ok":
                raise ValueError(f"Index chart unavailable for {INDEX_FEEDS[index_id]['symbol']}.")
            snapshot = build_index_snapshot(index_id, data, now=now)
            if stage:
                old_snap = repo.get_market_snapshot(index_id)
                diff = build_market_diff(old_snap, snapshot, label=INDEX_FEEDS[index_id]["label"])
                repo.stage_market_snapshot(
                    index_id,
                    asset_name=INDEX_FEEDS[index_id]["label"],
                    symbol=INDEX_FEEDS[index_id]["symbol"],
                    source_label=snapshot.get("source") or YAHOO_EOD_SOURCE,
                    source_url=source_url_for_symbol(INDEX_FEEDS[index_id]["symbol"]),
                    snapshot=snapshot,
                    diff=diff,
                )
            else:
                repo.save_market_snapshot(index_id, snapshot)
            out["refreshed"].append(index_id)
        except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError):   # includes odd provider payloads
            out["failed"].append(index_id)
    return out


def stage_index_snapshots(*, now: Optional[datetime] = None) -> dict:
    return refresh_index_snapshots(now=now, stage=True)


def expected_completed_session(now):
    day = now.date() - timedelta(days=int(now.time() < SESSION_CLOSE))
    while not equity_session(day):
        day -= timedelta(days=1)
    return day


def load_index_pulse(*, now: Optional[datetime] = None, sparkline_fn=None) -> list[dict]:
    """One card per index, in INDEX_FEEDS order. No network calls: reads stored snapshots only."""
    if sparkline_fn is None:
        from portal.backend.analysis_routes import sparkline_points
        sparkline_fn = sparkline_points

    now_ist = (now or datetime.now(timezone.utc)).astimezone(IST)
    cards = []
    for index_id in INDEX_FEEDS:
        snapshot = repo.get_market_snapshot(index_id)
        card = {"index_id": index_id, "label": INDEX_FEEDS[index_id]["label"], "status": "missing",
                "close": None, "close_date": None, "close_date_human": None,
                "change": None, "change_pct": None, "quote": None, "spark": "", "updated_at": None}
        if not snapshot:
            cards.append(card)
            continue
        last = (snapshot.get("last") or {})
        card.update({
            "status": "ok",
            "close": last.get("close"),
            "close_date": last.get("date"),
            "change": snapshot.get("change"),
            "change_pct": snapshot.get("change_pct"),
            "spark": sparkline_fn(snapshot),
            "updated_at": snapshot.get("updated_at") or snapshot.get("retrieved_at"),
        })
        if last.get("date"):
            try:
                close_day = datetime.fromisoformat(last["date"]).date()
                card["close_date_human"] = f"{close_day.day} {close_day.strftime('%b')} {close_day.year}"
                if close_day != expected_completed_session(now_ist):
                    card["status"] = "stale"
            except ValueError:
                pass
        retrieved = snapshot.get("retrieved_at") or ""
        quote = snapshot.get("quote")
        in_session = equity_session(now_ist.date()) and MARKET_OPEN <= now_ist.time() < MARKET_CLOSE
        if quote and retrieved and in_session:
            try:
                stamp = quote.get("observed_at") or f"{quote['date']}T{quote['time_ist']}:00+05:30"
                age = now_ist - datetime.fromisoformat(stamp)
                if 0 <= age.total_seconds() < _QUOTE_FRESH_SECONDS and quote.get("date") == now_ist.date().isoformat():
                    card["quote"] = quote
            except (KeyError, TypeError, ValueError):
                pass
        cards.append(card)
    return cards
