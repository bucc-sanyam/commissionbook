"""Deterministic fundamentals storytelling from reviewed annual figures.

Input is a list of yearly rows with numeric ₹ crore values. Output includes
derived ratios and plain-language observations. No forecasting.
"""
from __future__ import annotations

from typing import Any, Optional


def _ratio(a: Optional[float], b: Optional[float]) -> Optional[float]:
    return None if a is None or not b else a / b


def join_words(items: list[str]) -> str:
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def cagr(first: float, last: float, years: int) -> Optional[float]:
    if first <= 0 or last <= 0 or years <= 0:
        return None
    return (last / first) ** (1 / years) - 1


def build_fundamental_story(rows: list[dict[str, Any]], *, subject: str) -> dict[str, Any]:
    """rows: [{"year": "FY2022", "sales": 230, "operating_profit": 10, "net_profit": 4, "operating_cash_flow": -13}, ...]"""
    rows = sorted(rows, key=lambda r: r["year"])
    years = [r["year"] for r in rows]
    sales = [r["sales"] for r in rows]
    if any(s <= 0 for s in sales):
        raise ValueError("Sales must be positive for all charted years.")
    op = [r["operating_profit"] for r in rows]
    net = [r["net_profit"] for r in rows]
    ocf = [r["operating_cash_flow"] for r in rows]
    op_margin = [round(r * 100, 1) if (r := _ratio(o, s)) is not None else None for o, s in zip(op, sales)]
    net_margin = [round(r * 100, 1) if (r := _ratio(p, s)) is not None else None for p, s in zip(net, sales)]
    growth = [None] + [round((sales[i] / sales[i - 1] - 1) * 100, 1) if sales[i - 1] else None for i in range(1, len(sales))]
    sales_cagr = cagr(sales[0], sales[-1], len(sales) - 1)
    profit_multiple = _ratio(net[-1], net[0])
    cum_ocf, cum_net = sum(ocf), sum(net)
    conversion_total = _ratio(cum_ocf, cum_net)
    conversion_latest = _ratio(ocf[-1], net[-1])
    negative_cash_years = [y for y, c in zip(years, ocf) if c < 0]
    dips = [years[i] for i in range(1, len(sales)) if sales[i] < sales[i - 1]]

    sales_note = (
        f"Sales grew from ₹{sales[0]:,} cr in {years[0]} to ₹{sales[-1]:,} cr in {years[-1]}"
        + (f", about {sales_cagr * 100:.0f}% a year on average." if sales_cagr is not None else ".")
        + (f" Sales dipped in {join_words(dips)}." if dips else "")
    )
    margin_note = (
        (f"Operating margin (operating profit ÷ sales) moved from {op_margin[0]:.1f}% to {op_margin[-1]:.1f}%. "
         if op_margin[0] is not None and op_margin[-1] is not None else "")
        + f"Net profit went from ₹{net[0]:,} cr to ₹{net[-1]:,} cr"
        + (f", about {profit_multiple:.1f}× the starting level." if profit_multiple else ".")
    )
    cash_note = (
        f"Across these {len(years)} years the business generated ₹{cum_ocf:,} cr of operating cash flow against "
        f"₹{cum_net:,} cr of net profit"
        + (f" ({conversion_total:.2f}× cash per ₹1 of profit). " if conversion_total is not None else ". ")
        + (f"Operating cash flow was negative in {join_words(negative_cash_years)}. " if negative_cash_years else "")
        + (f"In {years[-1]} it was {conversion_latest:.2f}× net profit." if conversion_latest is not None else f"In {years[-1]} net profit was zero.")
    )
    notes = [
        {"id": "growth", "title": "Sales", "text": sales_note},
        {"id": "margin", "title": "Profitability", "text": margin_note},
        {"id": "cash", "title": "Cash", "text": cash_note},
    ]
    return {
        "subject": subject, "years": years, "sales": sales, "operating_profit": op, "net_profit": net,
        "operating_cash_flow": ocf, "operating_margin_pct": op_margin, "net_margin_pct": net_margin,
        "sales_growth_pct": growth, "sales_cagr_pct": round(sales_cagr * 100, 1) if sales_cagr is not None else None,
        "net_profit_multiple": round(profit_multiple, 2) if profit_multiple else None,
        "cash_conversion_total": round(conversion_total, 2) if conversion_total is not None else None,
        "cash_conversion_latest": round(conversion_latest, 2) if conversion_latest is not None else None,
        "negative_cash_years": negative_cash_years, "notes": notes,
    }


def _median_positive(values: list[float | None]) -> float | None:
    nums = sorted(float(v) for v in values if v is not None and float(v) > 0)
    if not nums:
        return None
    mid = len(nums) // 2
    if len(nums) % 2 == 1:
        return round(nums[mid], 2)
    return round((nums[mid - 1] + nums[mid]) / 2.0, 2)


def _pct_vs_median(company_val: float | None, peer_median: float | None) -> float | None:
    if company_val is None or peer_median is None or float(company_val) <= 0 or float(peer_median) <= 0:
        return None
    return round((float(company_val) / float(peer_median) - 1.0) * 100.0, 1)


def _classify_position(pct_diff: float | None) -> str:
    if pct_diff is None:
        return "unavailable"
    if pct_diff > 10.0:
        return "premium"
    if pct_diff < -10.0:
        return "discount"
    return "in_line"


def build_peer_valuation_summary(company: dict, peers: list[dict], *, sector: str) -> dict:
    """Compare company P/E and P/B against positive peer medians in the sector."""
    peer_median_pe = _median_positive([p.get("pe") for p in peers])
    peer_median_pb = _median_positive([p.get("pb") for p in peers])
    peer_median_ev_ebitda = _median_positive([p.get("ev_ebitda") for p in peers])
    pe_vs_median_pct = _pct_vs_median(company.get("pe"), peer_median_pe)
    pb_vs_median_pct = _pct_vs_median(company.get("pb"), peer_median_pb)
    pe_position = _classify_position(pe_vs_median_pct)
    pb_position = _classify_position(pb_vs_median_pct)

    parts: list[str] = []
    if pe_vs_median_pct is not None and peer_median_pe is not None:
        parts.append(f"P/E ({company.get('pe')}x) trades at a {pe_vs_median_pct:+.1f}% {pe_position.replace('_', ' ')} to the {sector} peer median ({peer_median_pe}x)")
    if pb_vs_median_pct is not None and peer_median_pb is not None:
        parts.append(f"P/B ({company.get('pb')}x) is {pb_vs_median_pct:+.1f}% vs. peer median ({peer_median_pb}x)")
    summary = "; ".join(parts) + "." if parts else f"Peer valuation comparison for {sector} is currently unavailable."

    return {
        "sector": sector,
        "company": company,
        "peers": peers,
        "peer_median_pe": peer_median_pe,
        "peer_median_pb": peer_median_pb,
        "peer_median_ev_ebitda": peer_median_ev_ebitda,
        "pe_vs_median_pct": pe_vs_median_pct,
        "pb_vs_median_pct": pb_vs_median_pct,
        "pe_position": pe_position,
        "pb_position": pb_position,
        "summary": summary,
    }


def build_shareholding_story(quarters: list[dict], *, subject: str) -> dict:
    """Analyze multi-quarter promoter, institutional, and retail shareholding shifts."""
    if not quarters:
        return {
            "subject": subject,
            "quarters": [],
            "latest": None,
            "promoter_change_pp": None,
            "retail_change_pp": None,
            "signal": "insufficient_history",
            "signal_label": "Insufficient history",
            "note": f"Shareholding history for {subject} is unavailable.",
        }

    first = quarters[0]
    latest = quarters[-1]
    promoter_change_pp = round(float(latest["promoters_pct"]) - float(first["promoters_pct"]), 2)
    retail_change_pp = round(float(latest["retail_pct"]) - float(first["retail_pct"]), 2)
    raw_pledge = latest.get("pledged_pct")
    pledged_pct = float(raw_pledge) if raw_pledge is not None else None
    pledge_caveat = " Check exchange filings for pledges, fresh issuance, or promoter reclassifications."

    if pledged_pct is not None and pledged_pct > 5.0:
        signal = "caution"
        signal_label = "Caution — pledged shares"
        note = (
            f"Promoters hold {latest['promoters_pct']}% ({promoter_change_pp:+.2f} pp) with "
            f"{pledged_pct:.2f}% pledged — elevated pledge risk alongside {retail_change_pp:+.2f} pp retail shift."
        )
    elif len(quarters) < 2:
        signal = "insufficient_history"
        signal_label = "Insufficient history"
        note = f"{subject} has only one quarter of shareholding data ({latest['quarter']}: Promoters {latest['promoters_pct']}%, Retail {latest['retail_pct']}%)."
    elif promoter_change_pp <= -1.0 and retail_change_pp >= 1.0:
        signal = "caution"
        signal_label = "Caution"
        note = (
            f"Promoter holding fell {promoter_change_pp:+.2f} pp while retail rose {retail_change_pp:+.2f} pp across "
            f"{len(quarters)} quarters — watch for dilution, reclassification, or distribution.{pledge_caveat}"
        )
    elif float(latest["promoters_pct"]) >= 50.0 and float(latest["retail_pct"]) <= 30.0 and promoter_change_pp >= -0.5:
        signal = "positive"
        signal_label = "High promoter stake"
        note = (
            f"Promoters hold {latest['promoters_pct']}% ({promoter_change_pp:+.2f} pp) with retail at "
            f"{latest['retail_pct']}% across {len(quarters)} quarters.{pledge_caveat}"
        )
    else:
        signal = "mixed"
        signal_label = "Mixed"
        note = (
            f"Promoters shifted {promoter_change_pp:+.2f} pp to {latest['promoters_pct']}% and retail shifted "
            f"{retail_change_pp:+.2f} pp to {latest['retail_pct']}%.{pledge_caveat}"
        )

    return {
        "subject": subject,
        "quarters": quarters,
        "latest": latest,
        "promoter_change_pp": promoter_change_pp,
        "retail_change_pp": retail_change_pp,
        "signal": signal,
        "signal_label": signal_label,
        "note": note,
    }


def build_fundamental_price_divergence(horizons: list[dict], *, subject: str) -> dict:
    """Compare cumulative sales + profit growth against stock price change across horizons."""
    rows: list[dict] = []
    available_horizons: list[str] = []
    unavailable_horizons: list[str] = []

    for h in horizons:
        horizon = h["horizon"]
        sales = h.get("sales_growth_pct")
        profit = h.get("profit_growth_pct")
        price = h.get("price_change_pct")

        if sales is not None and profit is not None and price is not None:
            combined = round(float(sales) + float(profit), 1)
            delta = round(combined - float(price), 1)
            sales_gap = round(float(sales) - float(price), 1)
            profit_gap = round(float(profit) - float(price), 1)
            if delta >= 15.0:
                reading = "fundamentals_ahead"
            elif delta <= -15.0:
                reading = "price_ahead"
            else:
                reading = "aligned"
            rows.append({
                "horizon": horizon,
                "basis": h.get("basis", "cumulative"),
                "sales_growth_pct": float(sales),
                "profit_growth_pct": float(profit),
                "price_change_pct": float(price),
                "combined_fundamental_pct": combined,
                "delta_pct": delta,
                "sales_vs_price_gap_pct": sales_gap,
                "profit_vs_price_gap_pct": profit_gap,
                "status": "ok",
                "reading": reading,
            })
            available_horizons.append(horizon)
        else:
            rows.append({
                "horizon": horizon,
                "basis": h.get("basis", "cumulative"),
                "sales_growth_pct": sales,
                "profit_growth_pct": profit,
                "price_change_pct": price,
                "combined_fundamental_pct": None,
                "delta_pct": None,
                "sales_vs_price_gap_pct": None,
                "profit_vs_price_gap_pct": None,
                "status": "unavailable",
                "reading": "unavailable",
            })
            unavailable_horizons.append(horizon)

    if available_horizons:
        avail_str = ", ".join(available_horizons)
        note = (
            f"Available horizons ({avail_str}) compare cumulative sales and profit growth against {subject}'s share price change. "
            "Always check operating cash flow, debt levels, and starting valuation before treating a gap as mispricing."
        )
    else:
        note = (
            f"Price-history horizons for {subject} are currently unavailable due to short listing history. "
            "Check cash flow, debt, and starting valuation once multi-year history is established."
        )

    return {
        "subject": subject,
        "rows": rows,
        "available_horizons": available_horizons,
        "unavailable_horizons": unavailable_horizons,
        "note": note,
    }
