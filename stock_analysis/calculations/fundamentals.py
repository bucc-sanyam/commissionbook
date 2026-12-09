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
    op = [r["operating_profit"] for r in rows]
    net = [r["net_profit"] for r in rows]
    ocf = [r["operating_cash_flow"] for r in rows]
    op_margin = [round(_ratio(o, s) * 100, 1) for o, s in zip(op, sales)]
    net_margin = [round(_ratio(p, s) * 100, 1) for p, s in zip(net, sales)]
    growth = [None] + [round((sales[i] / sales[i - 1] - 1) * 100, 1) for i in range(1, len(sales))]
    sales_cagr = cagr(sales[0], sales[-1], len(sales) - 1)
    profit_multiple = _ratio(net[-1], net[0])
    cum_ocf, cum_net = sum(ocf), sum(net)
    conversion_total = _ratio(cum_ocf, cum_net)
    conversion_latest = _ratio(ocf[-1], net[-1])
    negative_cash_years = [y for y, c in zip(years, ocf) if c < 0]
    dips = [years[i] for i in range(1, len(sales)) if sales[i] < sales[i - 1]]

    notes = [
        {"id": "growth", "title": "Sales", "text":
            f"Sales grew from ₹{sales[0]:,} cr in {years[0]} to ₹{sales[-1]:,} cr in {years[-1]}, about "
            f"{sales_cagr * 100:.0f}% a year on average." + (f" Sales dipped in {join_words(dips)}." if dips else "")},
        {"id": "margin", "title": "Profitability", "text":
            f"Operating margin (operating profit ÷ sales) moved from {op_margin[0]:.1f}% to {op_margin[-1]:.1f}%. "
            f"Net profit went from ₹{net[0]:,} cr to ₹{net[-1]:,} cr"
            + (f", about {profit_multiple:.1f}× the starting level." if profit_multiple else ".")},
        {"id": "cash", "title": "Cash", "text":
            f"Across these {len(years)} years the business generated ₹{cum_ocf:,} cr of operating cash flow against "
            f"₹{cum_net:,} cr of net profit ({conversion_total:.2f}× cash per ₹1 of profit). "
            + (f"Operating cash flow was negative in {join_words(negative_cash_years)}. " if negative_cash_years else "")
            + f"In {years[-1]} it was {conversion_latest:.2f}× net profit."},
    ]
    return {
        "subject": subject, "years": years, "sales": sales, "operating_profit": op, "net_profit": net,
        "operating_cash_flow": ocf, "operating_margin_pct": op_margin, "net_margin_pct": net_margin,
        "sales_growth_pct": growth, "sales_cagr_pct": round(sales_cagr * 100, 1) if sales_cagr else None,
        "net_profit_multiple": round(profit_multiple, 2) if profit_multiple else None,
        "cash_conversion_total": round(conversion_total, 2) if conversion_total is not None else None,
        "cash_conversion_latest": round(conversion_latest, 2) if conversion_latest is not None else None,
        "negative_cash_years": negative_cash_years, "notes": notes,
    }
