"""Reproducible financial ratios, technical indicators, corporate actions, and MCX series."""
from __future__ import annotations

from datetime import date, timedelta
from typing import Any, Optional


def compute_pe(price: Optional[float], eps: Optional[float]) -> dict[str, Any]:
    if price is None or eps is None:
        return {"value": None, "status": "unavailable", "reason": "Missing price or EPS"}
    if eps <= 0:
        return {"value": None, "status": "not_meaningful", "reason": "Non-positive EPS"}
    return {"value": round(price / eps, 2), "status": "ok", "unit": "x"}


def compute_pb(price: Optional[float], book_value_per_share: Optional[float]) -> dict[str, Any]:
    if price is None or book_value_per_share is None:
        return {"value": None, "status": "unavailable", "reason": "Missing price or book value"}
    if book_value_per_share <= 0:
        return {"value": None, "status": "not_meaningful", "reason": "Non-positive book value"}
    return {"value": round(price / book_value_per_share, 2), "status": "ok", "unit": "x"}


def compute_rsi(closes: list[float], period: int = 14) -> dict[str, Any]:
    if len(closes) < period + 1:
        return {"value": None, "status": "insufficient_history", "required": period + 1, "actual": len(closes)}
    deltas = [closes[i] - closes[i - 1] for i in range(1, len(closes))]
    gains = [max(d, 0.0) for d in deltas[:period]]
    losses = [abs(min(d, 0.0)) for d in deltas[:period]]
    avg_gain = sum(gains) / period
    avg_loss = sum(losses) / period
    for d in deltas[period:]:
        avg_gain = (avg_gain * (period - 1) + max(d, 0.0)) / period
        avg_loss = (avg_loss * (period - 1) + abs(min(d, 0.0))) / period
    if avg_loss == 0:
        return {"value": 100.0, "status": "ok", "period": period}
    rs = avg_gain / avg_loss
    rsi = 100.0 - (100.0 / (1.0 + rs))
    return {"value": round(rsi, 2), "status": "ok", "period": period}


def adjust_for_split(
    prices: list[dict[str, Any]],
    split_ratio: float,
    ex_date: str,
) -> list[dict[str, Any]]:
    """Adjust pre-ex_date prices by split_ratio (e.g. 2.0 for a 2-for-1 split)."""
    if split_ratio <= 0:
        raise ValueError("split_ratio must be positive")
    adjusted = []
    for row in prices:
        r = dict(row)
        if str(r.get("date", "")) < ex_date:
            for k in ("open", "high", "low", "close"):
                if r.get(k) is not None:
                    r[k] = round(float(r[k]) / split_ratio, 2)
        adjusted.append(r)
    return adjusted


def select_mcx_contract(
    contracts: list[dict[str, Any]],
    as_of_date: str,
) -> Optional[dict[str, Any]]:
    """Select nearest eligible unexpired MCX contract using documented liquidity rule."""
    eligible = [
        c for c in contracts
        if str(c.get("expiry", "")) >= as_of_date and float(c.get("open_interest", 0)) >= 0
    ]
    if not eligible:
        return None
    eligible.sort(key=lambda c: (str(c["expiry"]), -float(c.get("open_interest", 0))))
    return eligible[0]


def build_mcx_rolling_series(
    contracts: list[dict[str, Any]],
    as_of_date: str,
    roll_days_before_expiry: int = 5,
) -> dict[str, Any]:
    """Identify active contract and roll date for MCX GOLD rolling reference."""
    active = select_mcx_contract(contracts, as_of_date)
    if not active:
        return {"status": "unavailable", "reason": "No unexpired MCX contract available"}
    expiry_dt = date.fromisoformat(str(active["expiry"]))
    roll_dt = expiry_dt - timedelta(days=roll_days_before_expiry)
    next_contracts = [c for c in contracts if str(c.get("expiry", "")) > str(active["expiry"])]
    next_contract = select_mcx_contract(next_contracts, as_of_date)
    return {
        "status": "ok" if next_contract else "partial",
        "active_contract": active,
        "roll_date": roll_dt.isoformat(),
        "next_contract": next_contract,
        "missing_next_contract": next_contract is None,
        "roll_policy_version": "mcx-gold-roll-v1",
    }
