"""Shared view-model adapter for imported stories (v2 JSON, v1 Markdown, and legacy)."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

from portal.backend.analysis_market import build_illustrative_outlook

CHAPTER_KINDS = {
    "equity": {
        "business": "flow",
        "growth": "sales_bars",
        "profit": "profit_margin",
        "cash": "cash_vs_profit",
        "valuation": "valuation_lesson",
        "shareholding": "shareholding",
        "divergence": "growth_vs_price",
        "chart": "technical",
        "news": "timeline",
        "verdict": "verdict",
        "takeaways": "takeaways",
        "outlook": "outlook",
    },
    "commodity": {
        "business": "flow",
        "demand": "demand_bars",
        "drivers": "drivers",
        "contract": "lot_lesson",
        "chart": "technical",
        "news": "timeline",
        "verdict": "verdict",
        "takeaways": "takeaways",
        "outlook": "outlook",
    },
    "ipo": {
        "business": "flow",
        "issue_structure": "ipo_issue",
        "growth": "sales_bars",
        "profit": "profit_margin",
        "cash": "cash_vs_profit",
        "ownership_lockin": "ipo_ownership",
        "valuation": "valuation_lesson",
        "risks_rhp": "timeline",
        "verdict": "verdict",
        "takeaways": "takeaways",
    },
}

_IPO_STAGE_LABELS = {
    "draft": "DRHP Filed",
    "pre_open": "Upcoming",
    "bidding": "Open Now",
    "closed": "Closed",
    "allotted": "Allotted",
    "listed": "Listed",
    "postponed": "Postponed",
    "withdrawn": "Withdrawn",
}

_IPO_PRICING_LABELS = {
    "book_built": "Book Built",
    "fixed_price": "Fixed Price",
}

_IPO_OBJECT_CATEGORY_LABELS = {
    "capex": "Capex",
    "debt_repayment": "Debt Repayment",
    "working_capital": "Working Capital",
    "acquisitions": "Acquisitions",
    "gcp": "General Corporate",
    "other": "Other",
}

DEFAULT_SCENARIO_NAMES = {
    "bull": "Upside case",
    "base": "Base case",
    "bear": "Downside case",
}

_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _num(val: Any) -> str:
    if isinstance(val, int) or (isinstance(val, float) and val.is_integer()):
        return str(int(val))
    return f"{val:g}" if isinstance(val, (int, float)) else str(val)


def _short_label(text: str, limit: int = 12) -> str:
    words = (text or "").split()
    out = ""
    for w in words:
        cand = f"{out} {w}".strip()
        if len(cand) <= limit:
            out = cand
        else:
            break
    if out:
        return out
    return (text or "Event")[:limit].strip() or "Event"


def _iso_to_utc_seconds(iso_date: str) -> int:
    dt = datetime.strptime(iso_date, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    return int(dt.timestamp())


def _quarter_label(iso_date: str) -> str:
    try:
        m = int(iso_date[5:7])
        return f"{_MONTHS[m - 1]} {iso_date[:4]}"
    except Exception:
        return iso_date


def _take_first_block(ch: dict[str, Any], block_type: str) -> Optional[dict[str, Any]]:
    blocks = ch.get("blocks") or []
    for i, blk in enumerate(blocks):
        if blk.get("type") == block_type:
            return blocks.pop(i)
    return None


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
        "source_kind": "report",
        "has_ohlc": has_ohlc,
    }


def _complete_annual_rows(annuals: Optional[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[str]]:
    keys = ("sales", "operating_profit", "net_profit", "operating_cash_flow")
    rows: list[dict[str, Any]] = []
    dropped: list[str] = []
    for r in sorted((annuals or {}).get("rows") or [], key=lambda r: r["year"]):
        if all(isinstance(r.get(k), (int, float)) and not isinstance(r.get(k), bool) for k in keys):
            rows.append(r)
        else:
            dropped.append(r["year"])
    return rows, dropped


def _safe_fundamentals(
    annuals: Optional[dict[str, Any]],
    subject: str,
    diagnostics: list[dict[str, str]],
) -> Optional[dict[str, Any]]:
    if not annuals or not annuals.get("rows"):
        return None
    rows, dropped = _complete_annual_rows(annuals)
    if dropped:
        diagnostics.append({
            "level": "info",
            "chapter": "growth",
            "message": f"{', '.join(dropped)} omitted (incomplete); {len(rows)} complete years charted.",
        })
    if len(rows) < 3:
        diagnostics.append({
            "level": "warn",
            "chapter": "growth",
            "message": f"At least 3 complete annual rows are needed for sales/profit/cash charts (found {len(rows)}); charts hidden.",
        })
        return None
    try:
        from stock_analysis.calculations.fundamentals import build_fundamental_story
        return build_fundamental_story(
            [
                {
                    "year": r["year"],
                    "sales": r["sales"],
                    "operating_profit": r["operating_profit"],
                    "net_profit": r["net_profit"],
                    "operating_cash_flow": r["operating_cash_flow"],
                }
                for r in rows
            ],
            subject=subject,
        )
    except Exception:
        diagnostics.append({
            "level": "warn",
            "chapter": "growth",
            "message": "Annual figures could not be summarised (check for zero or non-positive base values).",
        })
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


def _safe_shareholding(
    ownership: Optional[dict[str, Any]],
    subject: str,
    diagnostics: list[dict[str, str]],
) -> Optional[dict[str, Any]]:
    if not ownership or not ownership.get("rows"):
        return None
    usable = [
        r for r in ownership["rows"]
        if isinstance(r.get("promoter_pct"), (int, float)) and isinstance(r.get("retail_pct"), (int, float))
    ]
    if len(usable) < 2:
        diagnostics.append({
            "level": "info",
            "chapter": "shareholding",
            "message": "At least 2 quarters with promoter and retail percentages are needed to chart shareholding.",
        })
        return None
    try:
        from stock_analysis.calculations.fundamentals import build_shareholding_story
        quarters = [
            {
                "quarter": _quarter_label(r["quarter_end"]),
                "quarter_end": r["quarter_end"],
                "promoters_pct": r["promoter_pct"],
                "fii_pct": r["fii_pct"],
                "dii_pct": r["dii_pct"],
                "retail_pct": r["retail_pct"],
            }
            for r in usable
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
                "sales_growth_pct": r["sales_pct"],
                "profit_growth_pct": r["profit_pct"],
                "price_change_pct": r["price_pct"],
                "financial_from": r["financial_from"],
                "financial_to": r["financial_to"],
                "price_from": r["price_from"],
                "price_to": r["price_to"],
            }
            for r in bvp["rows"]
        ]
        res = build_fundamental_price_divergence(rows, subject=subject)
        if res and res.get("rows"):
            by_h = {r["horizon"]: r for r in rows}
            for out_row in res["rows"]:
                src = by_h.get(out_row["horizon"]) or {}
                out_row.setdefault("financial_from", src.get("financial_from"))
                out_row.setdefault("financial_to", src.get("financial_to"))
                out_row.setdefault("price_from", src.get("price_from"))
                out_row.setdefault("price_to", src.get("price_to"))
        return res
    except Exception:
        return None


def _demand_from_balances(
    balances: Optional[dict[str, Any]],
    diagnostics: list[dict[str, str]],
) -> Optional[dict[str, Any]]:
    if not balances or not balances.get("rows"):
        return None
    groups: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
    order: list[tuple[str, str, str]] = []
    for r in balances["rows"]:
        key = (r["period"], r["group"], r["unit"])
        if key not in groups:
            groups[key] = []
            order.append(key)
        groups[key].append(r)

    for key in order:
        grp_rows = groups[key]
        if 3 <= len(grp_rows) <= 6 and all(
            isinstance(r.get("value"), (int, float)) and not isinstance(r.get("value"), bool) and r["value"] >= 0
            for r in grp_rows
        ):
            period, group, unit = key
            geos = {r["geography"] for r in grp_rows}
            single_geo = next(iter(geos)) if len(geos) == 1 else None
            title_base = f"{group[:1].upper() + group[1:]}, {period}"
            if single_geo:
                title_base = f"{single_geo} {title_base}"
            out_rows = [
                [r["measure"] if single_geo else f"{r['geography']} · {r['measure']}", r["value"]]
                for r in grp_rows
            ]
            return {
                "title": title_base,
                "unit": unit,
                "rows": out_rows,
                "source": ", ".join(balances.get("refs") or []),
                "caption": balances.get("basis", ""),
            }

    diagnostics.append({
        "level": "info",
        "chapter": "demand",
        "message": "demand: the first 3–6 balances rows must share period, group and unit with non-negative values.",
    })
    return None


def _fmt_iso_short(iso_str: Optional[str]) -> Optional[str]:
    if not iso_str:
        return None
    try:
        dt = datetime.strptime(iso_str, "%Y-%m-%d")
        return f"{dt.day} {_MONTHS[dt.month - 1]} {dt.year}"
    except Exception:
        return iso_str


def _fmt_iso_window(open_iso: Optional[str], close_iso: Optional[str]) -> str:
    if open_iso and close_iso:
        try:
            d1 = datetime.strptime(open_iso, "%Y-%m-%d")
            d2 = datetime.strptime(close_iso, "%Y-%m-%d")
            if d1.year == d2.year and d1.month == d2.month:
                return f"{d1.day}–{d2.day} {_MONTHS[d1.month - 1]} {d1.year}"
            if d1.year == d2.year:
                return f"{d1.day} {_MONTHS[d1.month - 1]}–{d2.day} {_MONTHS[d2.month - 1]} {d1.year}"
            return f"{d1.day} {_MONTHS[d1.month - 1]} {d1.year}–{d2.day} {_MONTHS[d2.month - 1]} {d2.year}"
        except Exception:
            return f"{open_iso} to {close_iso}"
    if open_iso:
        return f"Opens {_fmt_iso_short(open_iso)}"
    if close_iso:
        return f"Closes {_fmt_iso_short(close_iso)}"
    return "Dates TBD"


def _fmt_comma(val: Any) -> str:
    if isinstance(val, int) or (isinstance(val, float) and val.is_integer()):
        return f"{int(val):,}"
    if isinstance(val, float):
        return f"{val:,.2f}".rstrip("0").rstrip(".")
    return str(val)


def build_ipo_summary(
    datasets: dict[str, Any],
    *,
    board: Optional[str] = None,
    icdr_route: Optional[str] = None,
) -> Optional[dict[str, Any]]:
    """Build compact display summary for an IPO story from datasets.issue_terms."""
    it = datasets.get("issue_terms")
    if not isinstance(it, dict):
        return None
    low = it.get("price_band_low")
    high = it.get("price_band_high")
    fixed = it.get("fixed_offer_price")
    final = it.get("final_offer_price")
    if final is not None:
        price_display = f"₹{_fmt_comma(final)}"
    elif fixed is not None:
        price_display = f"₹{_fmt_comma(fixed)}"
    elif low is not None and high is not None:
        price_display = f"₹{_fmt_comma(low)}–₹{_fmt_comma(high)}" if low != high else f"₹{_fmt_comma(high)}"
    elif high is not None:
        price_display = f"Up to ₹{_fmt_comma(high)}"
    elif low is not None:
        price_display = f"From ₹{_fmt_comma(low)}"
    else:
        price_display = "Price TBD"

    ref_price = next((p for p in (final, fixed, high, low) if p is not None), None)
    lot_size = int(it["lot_size"]) if it.get("lot_size") is not None else None
    lot_display = f"{lot_size:,} shares" if lot_size is not None else "Lot TBD"
    min_lot_amount = round(lot_size * ref_price) if (lot_size is not None and ref_price is not None) else None
    min_lot_display = f"₹{min_lot_amount:,}" if min_lot_amount is not None else None

    fresh = it.get("fresh_issue_cr")
    ofs = it.get("ofs_cr")
    total = it.get("total_issue_cr")
    if total is not None:
        size_display = f"₹{_fmt_comma(total)} Cr"
    elif fresh is not None and ofs is not None:
        size_display = f"₹{_fmt_comma(fresh + ofs)} Cr"
    elif fresh is not None:
        size_display = f"₹{_fmt_comma(fresh)} Cr fresh"
    elif ofs is not None:
        size_display = f"₹{_fmt_comma(ofs)} Cr OFS"
    else:
        size_display = "Size TBD"

    stage = it.get("offer_stage") or "draft"
    board_label = "Mainboard" if board == "mainboard" else ("SME" if board == "sme" else None)
    pricing_method = it.get("pricing_method")
    is_pure_ofs = bool(fresh is not None and fresh == 0 and ofs is not None and ofs > 0)
    post_shares = it.get("post_issue_shares_cr")
    market_cap_cr = round(ref_price * post_shares, 1) if (ref_price is not None and post_shares is not None) else None
    market_cap_display = f"₹{_fmt_comma(market_cap_cr)} Cr" if market_cap_cr is not None else None
    qib_pct, nii_pct, retail_pct = it.get("qib_pct"), it.get("nii_pct"), it.get("retail_pct")
    quota_parts = [
        f"{_num(pct)}% {lbl}"
        for lbl, pct in (("QIB", qib_pct), ("NII", nii_pct), ("Retail", retail_pct))
        if pct is not None
    ]
    quota_display = " · ".join(quota_parts) if quota_parts else None
    discount_parts = []
    if it.get("retail_discount_rs"):
        discount_parts.append(f"Retail -₹{_fmt_comma(it['retail_discount_rs'])}")
    if it.get("employee_discount_rs"):
        discount_parts.append(f"Emp -₹{_fmt_comma(it['employee_discount_rs'])}")
    discount_display = " · ".join(discount_parts) if discount_parts else None

    sub_ds = datasets.get("subscription") if isinstance(datasets, dict) else None
    sub_display = None
    sub_headline = None
    retail_odds_display = None
    if isinstance(sub_ds, dict) and sub_ds.get("rows"):
        total_row = next((r for r in sub_ds["rows"] if str(r.get("category") or "").strip().casefold().startswith("total")), None)
        pick = total_row or sub_ds["rows"][-1]
        pick_times = pick.get("subscription_times")
        pick_cnt = pick.get("subscribers_count")
        if isinstance(pick_times, (int, float)) and not isinstance(pick_times, bool):
            sub_display = f"{pick_times:,.2f}x"
            sub_headline = f"{pick_times:,.2f}x subscribed" + (f" · {pick_cnt:,} subscribers" if isinstance(pick_cnt, int) and not isinstance(pick_cnt, bool) else "")
        elif isinstance(pick_cnt, int) and not isinstance(pick_cnt, bool):
            sub_display = f"{pick_cnt:,} bids"
            sub_headline = f"{pick_cnt:,} subscribers"
        retail_row = next(
            (r for r in sub_ds["rows"] if any(tok in str(r.get("category") or "").casefold() for tok in ("retail", "rii"))),
            None,
        )
        if retail_row:
            rt = retail_row.get("subscription_times")
            if isinstance(rt, (int, float)) and not isinstance(rt, bool) and rt > 0:
                retail_odds_display = f"~1 in {max(1, round(rt)):,}" if rt > 1 else "Up to 100%"

    return {
        "offer_stage": stage,
        "offer_stage_label": _IPO_STAGE_LABELS.get(stage, stage.replace("_", " ").title()),
        "board": board,
        "board_label": board_label,
        "icdr_route": icdr_route,
        "pricing_method": pricing_method,
        "pricing_method_label": _IPO_PRICING_LABELS.get(pricing_method, "Undetermined"),
        "price_display": price_display,
        "reference_price": ref_price,
        "face_value": it.get("face_value"),
        "lot_size": lot_size,
        "lot_display": lot_display,
        "min_lot_amount": min_lot_amount,
        "min_lot_display": min_lot_display,
        "fresh_issue_cr": fresh,
        "ofs_cr": ofs,
        "total_issue_cr": total,
        "issue_size_display": size_display,
        "is_pure_ofs": is_pure_ofs,
        "pre_issue_shares_cr": it.get("pre_issue_shares_cr"),
        "post_issue_shares_cr": post_shares,
        "market_cap_cr": market_cap_cr,
        "market_cap_display": market_cap_display,
        "quota_display": quota_display,
        "discount_display": discount_display,
        "registrar": it.get("registrar"),
        "subscription_display": sub_display,
        "subscription_headline": sub_headline,
        "retail_odds_display": retail_odds_display,
        "open_date": it.get("open_date"),
        "close_date": it.get("close_date"),
        "allotment_date": it.get("allotment_date"),
        "listing_date": it.get("listing_date"),
        "open_display": _fmt_iso_short(it.get("open_date")),
        "close_display": _fmt_iso_short(it.get("close_date")),
        "allotment_display": _fmt_iso_short(it.get("allotment_date")),
        "listing_display": _fmt_iso_short(it.get("listing_date")),
        "window_display": _fmt_iso_window(it.get("open_date"), it.get("close_date")),
    }


def build_summary_payload(parsed: dict[str, Any]) -> dict[str, Any]:
    """Build library index summary payload stored alongside imported stories."""
    payload: dict[str, Any] = {
        "hook": parsed["hook"],
        "research_date": parsed["research_date"],
        "industry": parsed["industry"],
        "asset_type": parsed["asset_type"],
        "currency": parsed["currency"],
        "quote_unit": parsed["quote_unit"],
        "chapter_count": parsed["chapter_count"],
    }
    if parsed.get("asset_type") == "ipo":
        ipo_sum = build_ipo_summary(
            parsed.get("datasets") or {},
            board=parsed.get("board"),
            icdr_route=parsed.get("icdr_route"),
        )
        if ipo_sum:
            payload["ipo"] = ipo_sum
    return payload


def _safe_ipo_issue(
    datasets: dict[str, Any],
    ipo_summary: Optional[dict[str, Any]],
) -> tuple[Optional[dict[str, Any]], Optional[dict[str, Any]]]:
    it = datasets.get("issue_terms")
    if not isinstance(it, dict) or not ipo_summary:
        return None, None
    obj_ds = datasets.get("objects_of_issue")
    obj_block = None
    objects_chart = None
    if isinstance(obj_ds, dict) and obj_ds.get("rows"):
        rows_out = []
        bars = []
        has_amounts = any(r.get("amount_cr") is not None for r in obj_ds["rows"])
        for r in obj_ds["rows"]:
            cat = r.get("category") or "other"
            amt = r.get("amount_cr")
            pct = r.get("pct_of_net_fresh")
            rows_out.append({
                "object": r["object"],
                "amount_cr": amt,
                "pct_of_net_fresh": pct,
                "category": cat,
                "category_label": _IPO_OBJECT_CATEGORY_LABELS.get(cat, cat.title()),
            })
            val = amt if has_amounts else pct
            if val is not None and val >= 0:
                bars.append([r["object"], float(val)])
        unit = "₹ Cr" if has_amounts else "% of net fresh"
        obj_block = {
            "basis": obj_ds.get("basis", ""),
            "refs": list(obj_ds.get("refs") or []),
            "rows": rows_out,
        }
        if len(bars) >= 2:
            objects_chart = {
                "title": "Objects of the Fresh Issue",
                "unit": unit,
                "rows": bars,
                "source": ", ".join(obj_ds.get("refs") or []),
                "caption": obj_ds.get("basis", ""),
            }
    res_ds = datasets.get("reservations")
    res_block = None
    if isinstance(res_ds, dict) and res_ds.get("rows"):
        res_block = {
            "basis": res_ds.get("basis", ""),
            "refs": list(res_ds.get("refs") or []),
            "rows": [
                {
                    "category": r["category"],
                    "quota_display": f"{_num(r['quota_pct'])}%" if r.get("quota_pct") is not None else "—",
                    "lots_display": f"{int(r['min_lots']):,}" if r.get("min_lots") is not None else "—",
                    "shares_display": f"{int(r['min_shares']):,}" if r.get("min_shares") is not None else "—",
                    "min_amount_display": f"₹{_fmt_comma(r['min_amount_rs'])}" if r.get("min_amount_rs") is not None else "—",
                    "max_amount_display": f"₹{_fmt_comma(r['max_amount_rs'])}" if r.get("max_amount_rs") is not None else "—",
                    "note": r.get("note") or "—",
                }
                for r in res_ds["rows"]
            ],
        }
    return {
        "basis": it.get("basis", ""),
        "refs": list(it.get("refs") or []),
        "summary": ipo_summary,
        "is_pure_ofs": ipo_summary["is_pure_ofs"],
        "objects": obj_block,
        "reservations": res_block,
    }, objects_chart


def _safe_ipo_anchor(datasets: dict[str, Any]) -> Optional[dict[str, Any]]:
    anc = datasets.get("anchor_book")
    if not isinstance(anc, dict) or not anc.get("rows"):
        return None
    return {
        "basis": anc.get("basis", ""),
        "as_of": _fmt_subscription_date(anc.get("as_of")),
        "refs": list(anc.get("refs") or []),
        "qib_anchor_display": f"{_num(anc['qib_anchor_pct'])}%" if anc.get("qib_anchor_pct") is not None else None,
        "amount_display": f"₹{_fmt_comma(anc['anchor_amount_cr'])} Cr" if anc.get("anchor_amount_cr") is not None else None,
        "price_display": f"₹{_fmt_comma(anc['anchor_price'])}" if anc.get("anchor_price") is not None else None,
        "top5_display": f"{_num(anc['top5_share_pct'])}%" if anc.get("top5_share_pct") is not None else None,
        "mf_display": f"{_num(anc['domestic_mf_pct'])}%" if anc.get("domestic_mf_pct") is not None else None,
        "rows": [
            {
                "investor": r["investor"],
                "category": r["category"],
                "allocation_display": f"₹{_fmt_comma(r['allocation_cr'])} Cr" if r.get("allocation_cr") is not None else "—",
                "pct_display": f"{_num(r['pct_of_anchor'])}%" if r.get("pct_of_anchor") is not None else "—",
            }
            for r in anc["rows"]
        ],
    }


def _safe_ipo_ownership(
    datasets: dict[str, Any],
    ref_price: Optional[float] = None,
) -> tuple[Optional[dict[str, Any]], Optional[dict[str, Any]]]:
    trans = datasets.get("ownership_transition")
    lockin = datasets.get("lockin_schedule")
    if not (isinstance(trans, dict) and trans.get("rows")) and not (isinstance(lockin, dict) and lockin.get("rows")):
        return None, None

    trans_block = None
    chart_payload = None
    mps_note = None
    if isinstance(trans, dict) and trans.get("rows"):
        rows = trans["rows"]
        enriched_rows = []
        for r in rows:
            waca = r.get("waca_per_share")
            mult = (
                f"{ref_price / waca:,.1f}x"
                if (ref_price is not None and isinstance(waca, (int, float)) and not isinstance(waca, bool) and waca > 0)
                else "—"
            )
            enriched_rows.append({**r, "offer_vs_waca_display": mult})
            grp = str(r.get("holder_group") or "").casefold()
            post_pct = r.get("post_issue_pct")
            if "promoter" in grp and isinstance(post_pct, (int, float)) and post_pct > 75.0:
                mps_note = "Promoter post-issue holding exceeds 75%; SEBI minimum public shareholding (MPS) rules require future public dilution to ≤75%."
        trans_block = {
            "basis": trans.get("basis", ""),
            "refs": list(trans.get("refs") or []),
            "rows": enriched_rows,
            "mps_note": mps_note,
        }
        groups = [r["holder_group"] for r in rows]
        pre_vals = [r.get("pre_issue_pct") for r in rows]
        post_vals = [r.get("post_issue_pct") for r in rows]
        if any(v is not None for v in pre_vals) or any(v is not None for v in post_vals):
            chart_payload = {
                "groups": groups,
                "series": [
                    {"name": "Pre-Issue %", "color": "#8b949e", "values": [v if v is not None else 0 for v in pre_vals]},
                    {"name": "Post-Issue %", "color": "#2f6fed", "values": [v if v is not None else 0 for v in post_vals]},
                ],
                "unit": "%",
            }

    lockin_block = None
    if isinstance(lockin, dict) and lockin.get("rows"):
        lockin_block = {
            "basis": lockin.get("basis", ""),
            "refs": list(lockin.get("refs") or []),
            "rows": lockin["rows"],
        }

    return {
        "transition": trans_block,
        "lockin": lockin_block,
    }, chart_payload


def _fmt_share_count(val: Any) -> str:
    if isinstance(val, int) and not isinstance(val, bool):
        return f"{val:,}"
    if isinstance(val, float):
        if val.is_integer():
            return f"{int(val):,}"
        return f"{val:,.2f}".rstrip("0").rstrip(".")
    return "—"


def _fmt_subscription_date(iso_str: Optional[str]) -> Optional[str]:
    if not isinstance(iso_str, str) or len(iso_str) != 10:
        return None
    try:
        dt = datetime.strptime(iso_str, "%Y-%m-%d")
        return f"{dt.day} {_MONTHS[dt.month - 1]} {dt.year}"
    except Exception:
        return iso_str


def _safe_ipo_subscription(datasets: dict[str, Any]) -> Optional[dict[str, Any]]:
    sub = datasets.get("subscription")
    if not isinstance(sub, dict) or not sub.get("rows"):
        return None
    rows_out = []
    for r in sub["rows"]:
        category = str(r.get("category") or "").strip()
        if not category:
            continue
        cnt = r.get("subscribers_count")
        times = r.get("subscription_times")
        rows_out.append({
            "category": category,
            "subscribers_count": cnt,
            "subscribers_display": f"{cnt:,}" if isinstance(cnt, int) and not isinstance(cnt, bool) else "—",
            "subscription_times": times,
            "times_display": f"{times:,.2f}x" if isinstance(times, (int, float)) and not isinstance(times, bool) else "—",
            "offered_display": _fmt_share_count(r.get("shares_offered")),
            "bid_display": _fmt_share_count(r.get("shares_bid")),
            "is_total": category.casefold().startswith("total"),
        })
    if not rows_out:
        return None
    return {
        "basis": sub.get("basis", ""),
        "as_of": _fmt_subscription_date(sub.get("as_of")),
        "refs": list(sub.get("refs") or []),
        "rows": rows_out,
    }


def _lot_from_spec(spec: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
    if not spec:
        return None
    qq = spec["quote_quantity"]
    lq = spec["lot_quantity"]
    ratio = lq / qq
    quote_label = f"per {_num(qq)} {spec['physical_unit']}"
    return {
        "quote_quantity": qq,
        "lot_quantity": lq,
        "physical_unit": spec["physical_unit"],
        "currency": spec["currency"],
        "ratio": ratio,
        "quote_label": quote_label,
        "move_label": f"Price move {quote_label}",
        "formula": f"Change in contract value = move {quote_label} × {_num(ratio)} × lots",
        "move_max": 5000,
    }


def _events_from_timeline(blk: dict[str, Any], diagnostics: list[dict[str, str]]) -> list[dict[str, Any]]:
    dated: list[dict[str, Any]] = []
    undated: list[dict[str, Any]] = []
    for ev in blk.get("events") or []:
        item = {
            "when": ev.get("when", ""),
            "date": ev.get("date"),
            "title": ev.get("title", ""),
            "text": ev.get("text", ""),
            "label": ev.get("label") or _short_label(ev.get("title", "")),
            "affects": list(ev.get("affects") or []),
            "refs": list(ev.get("refs") or []),
        }
        if item["date"]:
            dated.append(item)
        else:
            undated.append(item)
    dated.sort(key=lambda e: e["date"])
    if undated:
        diagnostics.append({
            "level": "info",
            "chapter": "news",
            "message": f"{len(undated)} timeline event(s) have no exact date (shown in timeline without chart markers).",
        })
    return dated + undated


def build_imported_story_view_model(
    imp_story: dict[str, Any],
    asset_id: str,
    *,
    feed_snapshot: Optional[dict[str, Any]] = None,
    market_config: Optional[dict[str, Any]] = None,
    known_terms: Optional[set[str] | dict[str, Any]] = None,
    todays_news: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """Build the unified template context for both preview and published detail."""
    is_v2 = imp_story.get("format") == "v2"
    asset_type = imp_story.get("asset_type", "equity")
    datasets = imp_story.get("datasets") or {}
    diagnostics: list[dict[str, str]] = []

    report_market = _build_market_from_v2(datasets.get("market")) if is_v2 else None
    market = feed_snapshot or report_market

    if market_config and not feed_snapshot:
        diagnostics.append({
            "level": "warn",
            "chapter": "chart",
            "message": f"The {market_config['label']} daily price feed has not loaded yet.",
        })
    elif not market_config and asset_type != "ipo":
        diagnostics.append({
            "level": "info",
            "chapter": "chart",
            "message": "Add tracking.price_feed (for example SILVERBEES.NS as a labelled proxy) to show the daily chart, RSI and outlook.",
        })

    if feed_snapshot and report_market:
        diagnostics.append({
            "level": "info",
            "chapter": "chart",
            "message": "datasets.market points are shown as a supplemental table because a live daily price feed is active.",
        })

    if market and market.get("sessions", 0) < 60:
        diagnostics.append({
            "level": "info",
            "chapter": "chart",
            "message": f"Short price history: {market['sessions']} session(s) available.",
        })

    if feed_snapshot:
        outlook = build_illustrative_outlook(feed_snapshot)
    elif report_market:
        if report_market.get("frequency") == "daily" and report_market.get("sessions", 0) >= 11:
            outlook = build_illustrative_outlook(report_market)
        else:
            outlook = {
                "available": False,
                "reason": "Illustrative volatility scenarios require at least 11 daily closing observations.",
            }
    else:
        outlook = None

    contract_spec = datasets.get("contract_spec") if is_v2 else imp_story.get("contract_spec")
    balances = datasets.get("balances") if is_v2 else None

    subject = imp_story["stock_name"]
    sector = imp_story.get("industry", "")
    fundamentals = _safe_fundamentals(datasets.get("annuals"), subject, diagnostics) if is_v2 else None
    peer_valuation = _safe_peers(datasets.get("peers"), sector) if is_v2 else None
    shareholding = _safe_shareholding(datasets.get("ownership"), subject, diagnostics) if is_v2 else None
    divergence = _safe_divergence(datasets.get("business_vs_price"), subject) if is_v2 else None
    demand = _demand_from_balances(balances, diagnostics) if is_v2 else None
    lot = _lot_from_spec(contract_spec) if is_v2 else None
    ipo_summary = (
        build_ipo_summary(
            datasets,
            board=imp_story.get("board"),
            icdr_route=imp_story.get("icdr_route"),
        )
        if (is_v2 and asset_type == "ipo")
        else None
    )
    ipo_issue, objects_chart = _safe_ipo_issue(datasets, ipo_summary) if asset_type == "ipo" else (None, None)
    ipo_anchor = _safe_ipo_anchor(datasets) if asset_type == "ipo" else None
    ipo_ownership, ipo_ownership_chart = (
        _safe_ipo_ownership(datasets, ipo_summary.get("reference_price") if ipo_summary else None)
        if asset_type == "ipo"
        else (None, None)
    )
    ipo_subscription = _safe_ipo_subscription(datasets) if asset_type == "ipo" else None

    chapters = [{**ch, "blocks": [dict(b) for b in ch.get("blocks", [])]} for ch in imp_story.get("chapters", [])]
    if asset_type != "ipo" and not any(ch.get("id") == "outlook" for ch in chapters):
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

    events: list[dict[str, Any]] = []
    optimism: list[str] = []
    caution: list[str] = []
    scenarios: list[dict[str, Any]] = []
    watch: list[str] = []
    takeaways: list[str] = []
    lesson_term: Optional[str] = None

    kind_map = CHAPTER_KINDS.get(asset_type, {})
    known_set = set(known_terms.keys()) if isinstance(known_terms, dict) else (set(known_terms) if known_terms else None)

    for ch in chapters:
        cid = ch.get("id")
        if is_v2 and ch.get("key_figure") and not ch.get("key_number"):
            ch["key_number"] = {"value": ch["key_figure"]["value"], "label": ch["key_figure"]["note"]}
            ch["key_figure"] = None
        if known_set is not None and ch.get("terms"):
            unknown_t = [t for t in ch["terms"] if t not in known_set]
            if unknown_t:
                diagnostics.append({
                    "level": "info",
                    "chapter": cid or "story",
                    "message": f"Ignored unknown glossary term ID(s): {', '.join(unknown_t)}.",
                })

        if is_v2:
            wanted = kind_map.get(cid)
            assigned: Optional[str] = None
            if wanted == "flow":
                blk = _take_first_block(ch, "flow")
                if blk:
                    ch["flow"] = [(s["label"], s["text"]) for s in blk.get("steps") or []]
                    ch["component_refs"] = list(blk.get("refs") or ch.get("refs") or [])
                    assigned = "flow"
                else:
                    diagnostics.append({"level": "info", "chapter": cid, "message": "No flow block found; showing narrative."})
            elif wanted in {"sales_bars", "profit_margin", "cash_vs_profit"}:
                if fundamentals is not None:
                    assigned = wanted
                    ch["component_refs"] = list((datasets.get("annuals") or {}).get("refs") or ch.get("refs") or [])
            elif wanted == "valuation_lesson":
                if peer_valuation is not None:
                    assigned = wanted
                    ch["component_refs"] = list((datasets.get("peers") or {}).get("refs") or ch.get("refs") or [])
            elif wanted == "shareholding":
                if shareholding is not None:
                    assigned = wanted
                    ch["component_refs"] = list((datasets.get("ownership") or {}).get("refs") or ch.get("refs") or [])
            elif wanted == "growth_vs_price":
                if divergence and any(r.get("status") == "ok" for r in divergence.get("rows") or []):
                    assigned = wanted
                    ch["component_refs"] = list((datasets.get("business_vs_price") or {}).get("refs") or ch.get("refs") or [])
            elif wanted == "demand_bars":
                if demand is not None:
                    assigned = wanted
                    ch["component_refs"] = list((balances or {}).get("refs") or ch.get("refs") or [])
            elif wanted == "drivers":
                blk = _take_first_block(ch, "drivers")
                if blk:
                    rows = blk.get("rows") or []
                    ch["drivers"] = [(r["driver"], r["mechanism"], r["effect"]) for r in rows]
                    ch["driver_readings"] = [r["reading"] for r in rows]
                    ch["component_refs"] = list(blk.get("refs") or ch.get("refs") or [])
                    assigned = "drivers"
                else:
                    diagnostics.append({"level": "info", "chapter": cid, "message": "No drivers block found; showing narrative."})
            elif wanted == "lot_lesson":
                if lot is not None:
                    assigned = "lot_lesson"
                    ch["component_refs"] = list((contract_spec or {}).get("refs") or ch.get("refs") or [])
            elif wanted == "ipo_issue":
                if ipo_issue is not None:
                    assigned = "ipo_issue"
                    ch["component_refs"] = list(ipo_issue.get("refs") or ch.get("refs") or [])
            elif wanted == "ipo_ownership":
                if ipo_ownership is not None:
                    assigned = "ipo_ownership"
                    comp_refs = (
                        (ipo_ownership.get("transition") or {}).get("refs")
                        or (ipo_ownership.get("lockin") or {}).get("refs")
                        or ch.get("refs")
                        or []
                    )
                    ch["component_refs"] = list(comp_refs)
            elif wanted == "technical":
                if feed_snapshot and feed_snapshot.get("sessions", 0) >= 2:
                    assigned = "technical"
                    ch["component_refs"] = list((datasets.get("market") or {}).get("refs") or ch.get("refs") or [])
                if feed_snapshot and report_market:
                    ch["blocks"].append({
                        "type": "table",
                        "caption": "Observations cited in the research",
                        "columns": ["Date", "Close", "Unit"],
                        "rows": [
                            [p["date"], p["close"], datasets["market"]["quote_unit"]]
                            for p in datasets["market"]["points"][:30]
                        ],
                    })
            elif wanted == "timeline":
                blk = _take_first_block(ch, "timeline")
                if blk:
                    events = _events_from_timeline(blk, diagnostics)
                    ch["component_refs"] = list(blk.get("refs") or ch.get("refs") or [])
                    assigned = "timeline"
                elif cid != "risks_rhp":
                    diagnostics.append({"level": "info", "chapter": cid, "message": "No timeline block found; showing narrative."})
            elif wanted == "verdict":
                blk = _take_first_block(ch, "verdict")
                if blk:
                    optimism = list(blk.get("optimism") or [])
                    caution = list(blk.get("caution") or [])
                    watch = list(blk.get("watch") or [])
                    unnamed = False
                    for sc in blk.get("scenarios") or []:
                        if not sc.get("name"):
                            unnamed = True
                        scenarios.append({
                            "case": sc["case"],
                            "name": sc.get("name") or DEFAULT_SCENARIO_NAMES.get(sc["case"], sc["case"].title()),
                            "text": sc["text"],
                        })
                    if unnamed:
                        diagnostics.append({
                            "level": "info",
                            "chapter": cid,
                            "message": "Default names applied to scenarios without explicit name fields.",
                        })
                    ch["component_refs"] = list(blk.get("refs") or ch.get("refs") or [])
                    assigned = "verdict"
                else:
                    diagnostics.append({"level": "info", "chapter": cid, "message": "No verdict block found; showing narrative."})
            elif wanted == "takeaways":
                blk = _take_first_block(ch, "bullets")
                if blk:
                    takeaways = list(blk.get("items") or [])[:5]
                    ch["component_refs"] = list(blk.get("refs") or ch.get("refs") or [])
                    assigned = "takeaways"
                else:
                    diagnostics.append({"level": "info", "chapter": cid, "message": "No bullets block found for takeaways."})
                if not lesson_term and ch.get("terms"):
                    if known_set is not None:
                        lesson_term = next((t for t in ch["terms"] if t in known_set), None)
                    else:
                        lesson_term = ch["terms"][0]
            elif wanted == "outlook":
                assigned = "outlook"

            ch["kind"] = assigned
            if asset_type == "ipo":
                tables = [b for b in ch.get("blocks", []) if b.get("type") == "table"]
                if tables:
                    ch["visible_tables"] = tables
                    ch["blocks"] = [b for b in ch["blocks"] if b.get("type") != "table"]

    bundle = {
        "asset": {
            "asset_id": asset_id,
            "name": subject,
            "asset_type": asset_type,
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

    active_cfg = market_config if feed_snapshot else None
    mkt_label = (active_cfg or {}).get("label") or (market or {}).get("label") or imp_story.get("listing", "")
    mkt_unit = (active_cfg or {}).get("unit") or (market or {}).get("unit") or imp_story.get("quote_unit", "₹ / share")
    mkt_is_proxy = bool((active_cfg or market or {}).get("is_proxy", False))
    mkt_proxy_note = (active_cfg or market or {}).get("proxy_note")

    market_ctx: dict[str, Any] = {
        "symbol": (active_cfg or {}).get("symbol") or imp_story.get("listing", ""),
        "label": mkt_label,
        "unit": mkt_unit,
        "subject": (active_cfg or {}).get("subject") or subject,
        "is_proxy": mkt_is_proxy,
        "proxy_note": mkt_proxy_note,
    }
    if mkt_is_proxy and active_cfg:
        market_ctx["proxy_outlook_title"] = "Proxy prices only."
        market_ctx["proxy_outlook_note"] = (
            f"These are {mkt_label} prices in {mkt_unit}, a stand-in for {subject}. "
            "They are not futures prices or targets and cannot be applied to a futures lot."
        )

    if asset_type == "ipo" and ipo_summary and ipo_summary.get("board_label"):
        kicker_text = f"{ipo_summary['board_label']} IPO · {imp_story.get('listing', '')} · {sector}"
    elif asset_type == "ipo":
        kicker_text = f"IPO story · {imp_story.get('listing', '')} · {sector}"
    else:
        kicker_text = f"{asset_type.title()} story · {imp_story.get('listing', '')} · {sector}"

    story_ctx: dict[str, Any] = {
        "kicker": kicker_text,
        "hook": imp_story.get("hook", ""),
        "events": events,
        "optimism": optimism,
        "caution": caution,
        "scenarios": scenarios,
        "scenarios_heading": "Three ways the IPO could play out" if asset_type == "ipo" else "Three ways the story could unfold",
        "watch": watch,
        "takeaways": takeaways,
        "lesson_term": lesson_term,
        "demand": demand,
        "lot": lot,
        "ipo": ipo_summary,
        "ipo_issue": ipo_issue,
        "ipo_anchor": ipo_anchor,
        "ipo_ownership": ipo_ownership,
        "ipo_subscription": ipo_subscription,
        "objects": objects_chart,
        "ipo_ownership_chart": ipo_ownership_chart,
        "fundamentals": (
            {
                "basis": (datasets.get("annuals") or {}).get("basis", ""),
                "source": ", ".join((datasets.get("annuals") or {}).get("refs") or []),
            }
            if datasets.get("annuals")
            else None
        ),
        "research_date": imp_story.get("research_date"),
        "financials_through": imp_story.get("financials_through"),
        "reporting_basis": imp_story.get("reporting_basis"),
        "market": market_ctx,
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

    r_date = imp_story.get("research_date") or ""
    if feed_snapshot and market_config:
        proxy_part = ", a proxy for this asset" if mkt_is_proxy else ""
        feed_sentence = f"Price charts use {mkt_label} end-of-day data from Yahoo Finance{proxy_part}."
    else:
        feed_sentence = "No daily price feed is configured."
    method_note = (
        f"Research as of {r_date}. Figures come from the cited sources; check company or exchange filings before relying on them. "
        f"{feed_sentence} Outlook ranges are illustrations of recent volatility, not forecasts."
    )

    research_ctx = {
        "sources": [
            (
                idx,
                f"{s['id']} · {s.get('label') or s.get('title') or 'Source ' + str(idx)}"
                if s.get("id")
                else (s.get("label") or s.get("title") or f"Source {idx}"),
                s.get("url", ""),
            )
            for idx, s in enumerate(imp_story.get("sources", []), start=1)
        ],
        "as_of": r_date,
        "reviewed": r_date,
        "why": None,
        "watch": None,
        "method_note": method_note,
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
        "diagnostics": diagnostics,
        "todays_news": todays_news,
    }
