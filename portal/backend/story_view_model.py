"""Shared view-model adapter for imported stories (v2 JSON, v1 Markdown, and legacy)."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

from portal.backend.analysis_market import build_illustrative_outlook


def _iso_to_utc_seconds(iso_date: str) -> int:
    dt = datetime.strptime(iso_date, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    return int(dt.timestamp())


def _build_market_from_v2(mkt: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
    if not mkt or not mkt.get("points"):
        return None
    points = mkt["points"]
    times = [_iso_to_utc_seconds(p["date"]) for p in points]
    closes = [p["close"] for p in points]
    has_ohlc = all(
        p.get("open") is not None and p.get("high") is not None and p.get("low") is not None
        for p in points
    )
    has_vol = all(p.get("volume") is not None for p in points)
    series: dict[str, Any] = {
        "time": times,
        "date": [p["date"] for p in points],
        "close": closes,
    }
    if has_ohlc:
        series["open"] = [p["open"] for p in points]
        series["high"] = [p["high"] for p in points]
        series["low"] = [p["low"] for p in points]
    if has_vol:
        series["volume"] = [p["volume"] for p in points]

    since_start = None
    if len(closes) >= 2 and isinstance(closes[0], (int, float)) and closes[0] > 0:
        since_start = round((closes[-1] - closes[0]) / closes[0] * 100.0, 2)

    return {
        "series": series,
        "first": {"date": points[0]["date"], "close": closes[0]},
        "last": {"date": points[-1]["date"], "close": closes[-1]},
        "sessions": len(points),
        "latest_close": closes[-1],
        "latest_date": points[-1]["date"],
        "returns": {"since_start": since_start} if since_start is not None else {},
        "unit": mkt["quote_unit"],
        "currency": mkt["currency"],
        "frequency": mkt["frequency"],
        "observation": mkt["observation"],
        "adjustment": mkt["adjustment"],
        "is_proxy": bool(mkt["is_proxy"]),
        "proxy_note": mkt.get("proxy_note"),
        "label": mkt["label"],
        "source": "report_supplied",
        "has_ohlc": has_ohlc,
    }


def _safe_fundamentals(annuals: Optional[dict[str, Any]], subject: str) -> Optional[dict[str, Any]]:
    if not annuals or not annuals.get("rows"):
        return None
    try:
        from stock_analysis.calculations.fundamentals import build_fundamental_story
        rows = [
            {
                "year": r["year"],
                "sales": r["sales"],
                "operating_profit": r["operating_profit"],
                "net_profit": r["net_profit"],
                "operating_cash_flow": r["operating_cash_flow"],
            }
            for r in annuals["rows"]
        ]
        return build_fundamental_story(rows, subject=subject)
    except Exception:
        return None


def _safe_peers(peers: Optional[dict[str, Any]], sector: str) -> Optional[dict[str, Any]]:
    if not peers or not peers.get("rows"):
        return None
    try:
        from stock_analysis.calculations.fundamentals import build_peer_valuation_summary
        subj = next((r for r in peers["rows"] if r["role"] == "subject"), None)
        others = [r for r in peers["rows"] if r["role"] == "peer"]
        if not subj:
            return None
        return build_peer_valuation_summary(subj, others, sector=sector)
    except Exception:
        return None


def _safe_shareholding(ownership: Optional[dict[str, Any]], subject: str) -> Optional[dict[str, Any]]:
    if not ownership or not ownership.get("rows"):
        return None
    try:
        from stock_analysis.calculations.fundamentals import build_shareholding_story
        quarters = [
            {
                "quarter": r["quarter_end"],
                "quarter_end": r["quarter_end"],
                "promoters_pct": r["promoter_pct"],
                "fii_pct": r["fii_pct"],
                "dii_pct": r["dii_pct"],
                "retail_pct": r["retail_pct"],
            }
            for r in ownership["rows"]
        ]
        return build_shareholding_story(quarters, subject=subject)
    except Exception:
        return None


def _safe_divergence(bvp: Optional[dict[str, Any]], subject: str) -> Optional[dict[str, Any]]:
    if not bvp or not bvp.get("rows"):
        return None
    try:
        from stock_analysis.calculations.fundamentals import build_fundamental_price_divergence
        rows = [
            {
                "horizon": r["horizon"],
                "sales_change_pct": r["sales_pct"],
                "profit_change_pct": r["profit_pct"],
                "price_change_pct": r["price_pct"],
                "financial_from": r["financial_from"],
                "financial_to": r["financial_to"],
                "price_from": r["price_from"],
                "price_to": r["price_to"],
            }
            for r in bvp["rows"]
        ]
        return build_fundamental_price_divergence(rows, subject=subject)
    except Exception:
        return None


def build_imported_story_view_model(
    imp_story: dict[str, Any],
    asset_id: str,
) -> dict[str, Any]:
    """Build the unified template context for both preview and published detail."""
    is_v2 = imp_story.get("format") == "v2"
    datasets = imp_story.get("datasets") or {}
    market = _build_market_from_v2(datasets.get("market")) if is_v2 else None

    outlook = None
    if market and market.get("frequency") == "daily" and market.get("sessions", 0) >= 11:
        outlook = build_illustrative_outlook(market)
    elif market:
        outlook = {
            "available": False,
            "reason": "Illustrative volatility scenarios require at least 11 daily closing observations.",
        }

    contract_spec = datasets.get("contract_spec") if is_v2 else imp_story.get("contract_spec")
    balances = datasets.get("balances") if is_v2 else None

    subject = imp_story["stock_name"]
    sector = imp_story.get("industry", "")
    fundamentals = _safe_fundamentals(datasets.get("annuals"), subject) if is_v2 else None
    peer_valuation = _safe_peers(datasets.get("peers"), sector) if is_v2 else None
    shareholding = _safe_shareholding(datasets.get("ownership"), subject) if is_v2 else None
    divergence = _safe_divergence(datasets.get("business_vs_price"), subject) if is_v2 else None

    chapters = list(imp_story.get("chapters", []))
    if not any(ch.get("id") == "outlook" for ch in chapters):
        chapters.append({
            "id": "outlook",
            "act": 4,
            "kind": "outlook",
            "short": "Our outlook",
            "question": "Where could the price go from here?",
            "answer": "Illustrative scenario paths based on the dated research snapshot.",
            "terms": [],
            "blocks": [],
            "refs": [],
        })

    bundle = {
        "asset": {
            "asset_id": asset_id,
            "name": subject,
            "asset_type": imp_story.get("asset_type", "equity"),
            "exchange": imp_story.get("listing", "NSE/BSE"),
            "currency": imp_story.get("currency", "INR"),
            "units": imp_story.get("quote_unit", "₹ / share"),
            "instrument": imp_story.get("instrument", "equity"),
            "contract": imp_story.get("contract"),
            "is_imported": True,
        },
        "series": [],
        "quotes": [],
        "forecasts": [],
    }

    verdict = next((block for chapter in chapters if chapter["id"] == "verdict"
                    for block in chapter.get("blocks", []) if block["type"] == "verdict"), {})

    story_ctx = {
        "kicker": f"{imp_story.get('asset_type', 'equity').title()} story · {imp_story.get('listing', '')} · {sector}",
        "hook": imp_story.get("hook", ""),
        "scenarios": verdict.get("scenarios", []),
        "watch": verdict.get("watch", []),
        "research_date": imp_story.get("research_date"),
        "financials_through": imp_story.get("financials_through"),
        "reporting_basis": imp_story.get("reporting_basis"),
        "market": {
            "symbol": imp_story.get("listing", ""),
            "label": (market or {}).get("label") or imp_story.get("listing", ""),
            "unit": (market or {}).get("unit") or imp_story.get("quote_unit", "₹ / share"),
            "subject": subject,
            "is_proxy": bool((market or {}).get("is_proxy", False)),
            "proxy_note": (market or {}).get("proxy_note"),
        },
        "stats": [
            {
                "label": str(k.get("label", "")).replace("**", "").replace("`", "").strip(),
                "value": str(k.get("value", "")).replace("**", "").strip(),
                "note": str(k.get("note", "")).replace("`", "").strip(),
                "refs": k.get("refs", []),
            }
            for k in imp_story.get("kpis", [])
        ],
        "chapters": chapters,
        "sources": imp_story.get("sources", []),
        "contract_spec": contract_spec,
        "commodity_balances": balances,
    }

    research_ctx = {
        "sources": [
            (idx, s.get("label") or s.get("title") or f"Source {idx}", s.get("url", ""))
            for idx, s in enumerate(imp_story.get("sources", []), start=1)
        ],
        "as_of": imp_story.get("research_date"),
        "financials_through": imp_story.get("financials_through"),
        "reporting_basis": imp_story.get("reporting_basis"),
    }

    return {
        "bundle": bundle,
        "research": research_ctx,
        "story": story_ctx,
        "fundamentals": fundamentals,
        "peer_valuation": peer_valuation,
        "shareholding": shareholding,
        "divergence": divergence,
        "market": market,
        "outlook": outlook,
    }
