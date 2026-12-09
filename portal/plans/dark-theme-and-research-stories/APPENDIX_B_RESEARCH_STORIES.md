# Appendix B: Research stories code

Use with `PLAN.md` Phases 3 and 4. All files below were run together with the tests in §B4 and §B9, which all passed.

### B1. Technical indicators and readings

**Target:** `stock_analysis/calculations/technicals.py`  
Pure functions: `sma`, `rsi_series` (Wilder, matches `compute_rsi`), `atr_series`, `max_drawdown`, and `build_technical_snapshot(candles, subject=, unit=)`. The snapshot returns status (`ok` with 60+ sessions, otherwise `limited`), returns, high and low, trend (`uptrend`/`downtrend`/`mixed`/`short_up`/`short_down`/`too_short`), RSI zone, daily move, volume ratio, chart series and **plain-language readings** with dates such as "3 Nov 2026". Sentences describe the past only.

````python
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
        "uptrend": f"The price is above its 20-day average ({_money(s20[-1])}), which is above its 50-day average "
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
````

### B2. Fundamentals story

**Target:** `stock_analysis/calculations/fundamentals.py`  
`build_fundamental_story(rows, subject=)` returns margins, growth, CAGR, profit multiple and cash conversion, plus three notes (sales, profitability, cash). Rows are ₹ crore figures by financial year.

````python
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
````

### B3. Glossary additions

Seven reviewed entries (`operating_margin`, `cagr`, `moving_average`, `volatility`, `drawdown`, `receivable_days`, `real_yield`) and calculators `operating_margin` and `cagr`. Before publishing to clients, replace generic Varsity URLs with specific chapter links if you prefer.

Apply from the repository root: `patch -p1 --dry-run < file.diff`, then without `--dry-run`. If a hunk fails, edit by hand using the context lines.

````diff
--- a/stock_analysis/learning/glossary.py
+++ b/stock_analysis/learning/glossary.py
@@ -213,6 +213,90 @@
         applicability=["commodity"],
         calculator_kind=None,
     ),
+    "operating_margin": GlossaryEntry(
+        term_id="operating_margin", version=1, term="Operating Margin",
+        short_definition="Operating profit as a percentage of sales. It shows how many rupees of operating profit a company keeps from every ₹100 of sales.",
+        why_it_matters="A rising margin means each rupee of sales leaves more profit, which can come from better prices, a richer product mix or lower costs.",
+        formula="Operating Margin (%) = Operating Profit ÷ Sales × 100",
+        example_inputs={"operating_profit": 42, "sales": 349, "unit": "₹ crore", "period": "FY2026"},
+        limitation="Margins differ by industry, and one-off items or accounting changes can move them. Compare similar companies and periods.",
+        check_question="A company has sales of ₹200 crore and operating profit of ₹30 crore. What is its operating margin?",
+        check_options=["6.7%", "15%", "30%"], check_answer_index=1,
+        check_explanation="₹30 crore ÷ ₹200 crore = 0.15, which is 15%.",
+        source_url="https://zerodha.com/varsity/", reviewed_at="2026-12-08", applicability=["equity"], calculator_kind="operating_margin",
+    ),
+    "cagr": GlossaryEntry(
+        term_id="cagr", version=1, term="CAGR (Compound Annual Growth Rate)",
+        short_definition="The steady yearly growth rate that would take a value from its starting level to its ending level over a period.",
+        why_it_matters="It summarises several years of uneven growth in one number, so companies and periods are easier to compare.",
+        formula="CAGR = (Ending value ÷ Starting value)^(1 ÷ years) − 1",
+        example_inputs={"start": 230, "end": 349, "years": 4, "unit": "₹ crore"},
+        limitation="CAGR hides the path. A dip in a middle year does not show up in the single number.",
+        check_question="Sales grow from ₹100 crore to ₹121 crore over two years. What is the CAGR?",
+        check_options=["10%", "10.5%", "21%"], check_answer_index=0,
+        check_explanation="(121 ÷ 100)^(1/2) − 1 = 1.1 − 1 = 10% a year.",
+        source_url="https://zerodha.com/varsity/", reviewed_at="2026-12-08", applicability=["equity", "commodity"], calculator_kind="cagr",
+    ),
+    "moving_average": GlossaryEntry(
+        term_id="moving_average", version=1, term="Moving Average",
+        short_definition="The average closing price over a fixed number of recent sessions, recalculated every day.",
+        why_it_matters="It smooths out daily noise so the direction of the trend is easier to see. Analysts often compare a short and a long average.",
+        formula="20-day average = sum of the last 20 closes ÷ 20",
+        example_inputs={"window": 20},
+        limitation="It lags the price and needs enough history: a 200-day average needs at least 200 sessions.",
+        check_question="Price is above its 20-day average, which is above its 50-day average. How is that usually described?",
+        check_options=["An uptrend", "A downtrend", "A guaranteed rise tomorrow"], check_answer_index=0,
+        check_explanation="That arrangement is the usual description of an uptrend. It describes the past, not what happens next.",
+        source_url="https://zerodha.com/varsity/", reviewed_at="2026-12-08", applicability=["equity", "commodity"],
+    ),
+    "volatility": GlossaryEntry(
+        term_id="volatility", version=1, term="Volatility",
+        short_definition="How much a price typically moves up or down over a period.",
+        why_it_matters="Higher volatility means wider swings in both directions and usually a bumpier ride for an investor.",
+        formula="Daily volatility ≈ standard deviation of daily % changes",
+        example_inputs={"window": 20},
+        limitation="Volatility measures the size of moves, not their direction, and it changes over time.",
+        check_question="One share typically moves about ±3.6% a day, another about ±1%. The first is…",
+        check_options=["More volatile", "Less volatile", "Certain to rise"], check_answer_index=0,
+        check_explanation="Larger typical moves mean higher volatility. It says nothing about direction.",
+        source_url="https://zerodha.com/varsity/", reviewed_at="2026-12-08", applicability=["equity", "commodity"],
+    ),
+    "drawdown": GlossaryEntry(
+        term_id="drawdown", version=1, term="Drawdown",
+        short_definition="The fall from a previous high to a later low, shown as a percentage.",
+        why_it_matters="It shows how painful the worst stretch was for someone who bought at the high.",
+        formula="Drawdown (%) = (Low − Previous high) ÷ Previous high × 100",
+        example_inputs={"high": 300, "low": 240},
+        limitation="Past drawdowns do not cap future ones. A new fall can be deeper.",
+        check_question="A price falls from ₹300 to ₹240. What is the drawdown?",
+        check_options=["−20%", "−25%", "−60%"], check_answer_index=0,
+        check_explanation="(240 − 300) ÷ 300 = −0.20, a 20% drawdown.",
+        source_url="https://zerodha.com/varsity/", reviewed_at="2026-12-08", applicability=["equity", "commodity"],
+    ),
+    "receivable_days": GlossaryEntry(
+        term_id="receivable_days", version=1, term="Receivable (Debtor) Days",
+        short_definition="Roughly how many days, on average, customers take to pay what they owe.",
+        why_it_matters="When customers take longer to pay, profit can be booked while cash stays tied up, which may need borrowing.",
+        formula="Debtor days ≈ Trade receivables ÷ Sales × 365",
+        example_inputs={"previous": 76, "latest": 125},
+        limitation="Year-end balances can be distorted by timing. Check the trend over several periods and the company's explanation.",
+        check_question="Debtor days rise from 76 to 125. What does that suggest?",
+        check_options=["Customers are taking longer to pay", "Sales doubled", "The company paid its suppliers faster"], check_answer_index=0,
+        check_explanation="More debtor days means money owed by customers is taking longer to arrive.",
+        source_url="https://zerodha.com/varsity/", reviewed_at="2026-12-08", applicability=["equity"],
+    ),
+    "real_yield": GlossaryEntry(
+        term_id="real_yield", version=1, term="Real Yield",
+        short_definition="A bond's interest rate minus expected inflation: the return left after rising prices are taken into account.",
+        why_it_matters="Gold pays no interest. When real yields rise, holding gold gives up more income, which can weigh on its price.",
+        formula="Real yield ≈ Nominal yield − Expected inflation",
+        example_inputs={"nominal_yield_pct": 6, "expected_inflation_pct": 4},
+        limitation="The link between real yields and gold is strong at times and weak at others; currencies and demand also matter.",
+        check_question="A bond yields 6% and expected inflation is 4%. What is the approximate real yield?",
+        check_options=["2%", "10%", "4%"], check_answer_index=0,
+        check_explanation="6% − 4% ≈ 2%.",
+        source_url="https://www.cmegroup.com/education/lessons/product-gold", reviewed_at="2026-12-08", applicability=["commodity"],
+    ),
 }
 
 
@@ -262,6 +346,21 @@
             "unit": "₹",
             "note": f"₹{move_per_10g:,.2f} per 10 g × 100 × {lots:g} lot(s) = ₹{impact:,.2f} before costs",
         }
+    if kind == "operating_margin":
+        op = float(inputs.get("operating_profit", 0))
+        sales = float(inputs.get("sales", 0))
+        if sales <= 0:
+            return {"ok": False, "error": "Sales must be positive."}
+        margin = op / sales * 100
+        return {"ok": True, "result": round(margin, 2), "unit": "%", "note": f"₹{op:,.2f} ÷ ₹{sales:,.2f} × 100 = {margin:.1f}%"}
+    if kind == "cagr":
+        start = float(inputs.get("start", 0))
+        end = float(inputs.get("end", 0))
+        years = float(inputs.get("years", 0))
+        if start <= 0 or end <= 0 or years <= 0:
+            return {"ok": False, "error": "Start value, end value and years must all be positive."}
+        growth = ((end / start) ** (1 / years) - 1) * 100
+        return {"ok": True, "result": round(growth, 2), "unit": "% a year", "note": f"({end:,.2f} ÷ {start:,.2f})^(1/{years:g}) − 1 = {growth:.1f}% a year"}
     return {"ok": False, "error": f"Unknown calculator kind: {kind}"}
````

### B4a. Tests: calculations

**Target:** `stock_analysis/tests/test_story_calculations.py`  

````python
import unittest

from stock_analysis.calculations.fundamentals import build_fundamental_story, cagr, join_words
from stock_analysis.calculations.metrics import compute_rsi
from stock_analysis.calculations.technicals import build_technical_snapshot, max_drawdown, rsi_series, sma

DAY = 86400
START = 1_790_000_000  # any fixed weekday-aligned timestamp works for these tests


def candles(closes, volume=1000):
    return [{"time": START + i * DAY, "open": c, "high": c + 1, "low": c - 1, "close": c, "volume": volume}
            for i, c in enumerate(closes)]


class TechnicalsTests(unittest.TestCase):
    def test_sma_and_rsi_match_reference(self):
        closes = [100 + (i % 7) - (i % 3) + i * 0.4 for i in range(40)]
        self.assertEqual(sma([1, 2, 3, 4], 2), [None, 1.5, 2.5, 3.5])
        self.assertEqual(rsi_series(closes)[-1], compute_rsi(closes)["value"])
        self.assertIsNone(rsi_series(closes[:10])[-1])

    def test_drawdown(self):
        self.assertEqual(max_drawdown([100, 120, 90, 130])["pct"], -25.0)

    def test_uptrend_needs_fifty_sessions(self):
        snap = build_technical_snapshot(candles([100 + i for i in range(80)]), subject="Example")
        self.assertEqual(snap["status"], "ok")
        self.assertEqual(snap["trend"], "uptrend")
        self.assertIn("uptrend", next(s["text"] for s in snap["narrative"] if s["id"] == "trend"))

    def test_short_history_is_limited_and_explained(self):
        snap = build_technical_snapshot(candles([100 + i for i in range(24)]), subject="Young listing")
        self.assertEqual(snap["status"], "limited")
        self.assertIsNone(snap["sma50"])
        self.assertEqual(snap["trend"], "short_up")
        self.assertTrue(any("Only 24 sessions" in line for line in snap["limitations"]))

    def test_missing_volume_skips_activity_sentence(self):
        snap = build_technical_snapshot(candles([100 + i for i in range(30)], volume=0), subject="Example")
        self.assertIsNone(snap["volume_ratio_20d"])
        self.assertNotIn("volume", [s["id"] for s in snap["narrative"]])

    def test_unavailable_without_history(self):
        self.assertEqual(build_technical_snapshot([], subject="Nothing")["status"], "unavailable")


class FundamentalsTests(unittest.TestCase):
    ROWS = [
        {"year": "FY2022", "sales": 230, "operating_profit": 10, "net_profit": 4, "operating_cash_flow": -13},
        {"year": "FY2023", "sales": 315, "operating_profit": 16, "net_profit": 6, "operating_cash_flow": -9},
        {"year": "FY2024", "sales": 296, "operating_profit": 16, "net_profit": 8, "operating_cash_flow": 3},
        {"year": "FY2025", "sales": 328, "operating_profit": 32, "net_profit": 21, "operating_cash_flow": 25},
        {"year": "FY2026", "sales": 349, "operating_profit": 42, "net_profit": 27, "operating_cash_flow": 35},
    ]

    def test_bls_polymers_figures(self):
        story = build_fundamental_story(self.ROWS, subject="BLS Polymers")
        self.assertEqual(story["sales_cagr_pct"], 11.0)
        self.assertEqual(story["operating_margin_pct"], [4.3, 5.1, 5.4, 9.8, 12.0])
        self.assertEqual(story["cash_conversion_total"], 0.62)
        self.assertEqual(story["cash_conversion_latest"], 1.3)
        self.assertEqual(story["negative_cash_years"], ["FY2022", "FY2023"])
        self.assertIn("negative in FY2022 and FY2023", story["notes"][2]["text"])
        self.assertIn("Sales dipped in FY2024.", story["notes"][0]["text"])

    def test_helpers(self):
        self.assertAlmostEqual(cagr(100, 121, 2), 0.1)
        self.assertIsNone(cagr(0, 10, 2))
        self.assertEqual(join_words(["A", "B", "C"]), "A, B and C")


if __name__ == "__main__":
    unittest.main()
````

### B4b. Tests: glossary

**Target:** `stock_analysis/tests/test_story_glossary.py`  

````python
import unittest

from stock_analysis.learning.glossary import GLOSSARY_ENTRIES, evaluate_calculator

NEW_TERMS = ("operating_margin", "cagr", "moving_average", "volatility", "drawdown", "receivable_days", "real_yield")


class StoryGlossaryTests(unittest.TestCase):
    def test_new_terms_are_complete(self):
        for term_id in NEW_TERMS:
            with self.subTest(term=term_id):
                entry = GLOSSARY_ENTRIES[term_id]
                self.assertEqual(entry.term_id, term_id)
                self.assertTrue(entry.short_definition and entry.why_it_matters and entry.limitation)
                self.assertLess(entry.check_answer_index, len(entry.check_options))
                self.assertTrue(entry.source_url.startswith("https://"))

    def test_new_calculators(self):
        margin = evaluate_calculator("operating_margin", {"operating_profit": 42, "sales": 349})
        self.assertTrue(margin["ok"])
        self.assertEqual(margin["result"], 12.03)
        growth = evaluate_calculator("cagr", {"start": 100, "end": 121, "years": 2})
        self.assertEqual(growth["result"], 10.0)
        self.assertFalse(evaluate_calculator("cagr", {"start": 0, "end": 121, "years": 2})["ok"])
        self.assertFalse(evaluate_calculator("operating_margin", {"operating_profit": 1, "sales": 0})["ok"])


if __name__ == "__main__":
    unittest.main()
````

### B5. Story content

**Target:** `portal/backend/research_stories.py`  
Editorial content for the three stories. **Chapter kinds** (each has a renderer in `story.html`): `flow`, `sales_bars`, `profit_margin`, `cash_vs_profit`, `valuation_lesson`, `technical`, `timeline`, `verdict`, `takeaways` (equities), and `demand_bars`, `drivers`, `lot_lesson` (commodity). Every number is quoted from `research_profiles.py` or computed from `fundamentals.rows`. Events without an exact date use `when` and get no chart marker.

````python
"""Editorial research stories. Facts come from RESEARCH_PROFILES (reviewed 8 Dec 2026).

Numbers in sentences are either quoted from the cited sources or computed from the
`fundamentals.rows` below by stock_analysis.calculations.fundamentals. Sentences about
prices are generated at runtime from the stored market snapshot, never written here.
"""

ACTS = {1: "The business", 2: "The numbers", 3: "The market", 4: "The verdict"}

STORIES = {
    "eq_bls_polymers": {
        "kicker": "Equity story · NSE: BLSPOLY · Polymer compounds",
        "hook": "A maker of cable and pipeline materials whose profit grew almost seven-fold in four years. "
                "The question now is whether cash keeps pace with profit.",
        "market": {"symbol": "BLSPOLY.NS", "label": "NSE: BLSPOLY", "unit": "₹ / share", "is_proxy": False,
                   "subject": "BLS Polymers"},
        "fundamentals": {
            "basis": "Standalone, year ended March, rounded to the nearest ₹ crore",
            "source": 2,
            "rows": [
                {"year": "FY2022", "sales": 230, "operating_profit": 10, "net_profit": 4, "operating_cash_flow": -13},
                {"year": "FY2023", "sales": 315, "operating_profit": 16, "net_profit": 6, "operating_cash_flow": -9},
                {"year": "FY2024", "sales": 296, "operating_profit": 16, "net_profit": 8, "operating_cash_flow": 3},
                {"year": "FY2025", "sales": 328, "operating_profit": 32, "net_profit": 21, "operating_cash_flow": 25},
                {"year": "FY2026", "sales": 349, "operating_profit": 42, "net_profit": 27, "operating_cash_flow": 35},
            ],
        },
        "chapters": [
            {"id": "business", "act": 1, "kind": "flow", "short": "What it does",
             "question": "What does BLS Polymers actually do?",
             "answer": "It turns plastic resins into specialised compounds that insulate and protect power and "
                       "telecom cables and coat pipelines. It also trades polymers made by others.",
             "flow": [
                 ["Buys resins and additives", "Prices move with petrochemical markets."],
                 ["Mixes specialised compounds", "Higher-specification grades can earn better prices."],
                 ["Sells to cable and pipe makers", "Customers qualify a supplier before they buy."],
                 ["Feeds power and telecom projects", "More projects do not automatically mean more orders for BLS."],
             ],
             "terms": []},
            {"id": "growth", "act": 2, "kind": "sales_bars", "short": "Growth",
             "question": "Is the business growing?",
             "answer": "Yes. Sales grew about 11% a year from FY2022 to FY2026, with one dip in FY2024.",
             "key_number": {"value": "11% a year", "label": "Average sales growth, FY2022–FY2026"},
             "lesson": "Sales (revenue) is the money a company receives for what it sells, before any costs. "
                       "Growth matters, but only if it is profitable and turns into cash. The next two chapters check both.",
             "terms": ["cagr"]},
            {"id": "profit", "act": 2, "kind": "profit_margin", "short": "Profitability",
             "question": "Is it becoming more profitable?",
             "answer": "Yes, markedly. Out of every ₹100 of sales, BLS kept about ₹4 as operating profit in FY2022 "
                       "and about ₹12 in FY2026.",
             "key_number": {"value": "12.0%", "label": "Operating margin in FY2026, up from 4.3% in FY2022"},
             "lesson": "Operating margin is operating profit divided by sales. A rising margin means each rupee of "
                       "sales leaves more profit, often because of better prices, a richer product mix or lower costs.",
             "terms": ["operating_margin", "eps"]},
            {"id": "cash", "act": 2, "kind": "cash_vs_profit", "short": "Cash",
             "question": "Does that profit turn into cash?",
             "answer": "Only recently. Cash flowed out in FY2022 and FY2023 despite reported profits; since FY2024 "
                       "it has been positive, and in FY2026 it was larger than profit.",
             "key_number": {"value": "1.30×", "label": "FY2026 operating cash flow ÷ net profit"},
             "extra": "Screener reports borrowings of ₹53 cr at March 2026, rising to ₹83 cr at September 2026. "
                      "These are different dates, so they should not be netted against the annual cash flow. [2]",
             "lesson": "Profit is an accounting measure; operating cash flow is the money that actually came in from "
                       "running the business. Money tied up in stock and unpaid customer bills can keep cash below profit.",
             "terms": ["cash_flow"]},
            {"id": "valuation", "act": 2, "kind": "valuation_lesson", "short": "Valuation",
             "question": "What is the market paying for it?",
             "answer": "Valuation links the price to the business. Try the P/E calculation with today's price and an "
                       "earnings-per-share figure from the latest annual report.",
             "lesson": "P/E tells you how many rupees buyers pay for ₹1 of yearly earnings per share. Compare it only "
                       "with similar companies and periods, and remember that very young listings can be volatile.",
             "terms": ["pe", "pb", "face_value"]},
            {"id": "chart", "act": 3, "kind": "technical", "short": "The chart",
             "question": "What does the price chart say?",
             "answer": "The chart shows how buyers and sellers have priced the story so far. It describes the past, "
                       "and BLS has only a short trading history.",
             "terms": ["moving_average", "rsi", "volatility", "drawdown"]},
            {"id": "news", "act": 3, "kind": "timeline", "short": "What happened",
             "question": "What has happened recently?",
             "answer": "Two company updates in November explain much of the recent attention.",
             "terms": []},
            {"id": "verdict", "act": 4, "kind": "verdict", "short": "Both sides",
             "question": "What could go right, and what could go wrong?",
             "answer": "The improvement in margins and cash is real but recent. Feedstock costs, borrowing and a short "
                       "price history are the main reasons for caution.",
             "terms": []},
            {"id": "takeaways", "act": 4, "kind": "takeaways", "short": "Takeaways",
             "question": "What should you remember?",
             "answer": "Three ideas carry the whole story.",
             "terms": []},
        ],
        "events": [
            {"date": "2026-11-18", "label": "Results", "title": "Results and investor presentation",
             "text": "The company filed a results release and an investor presentation. The indexed release reports "
                     "Q2 profit after tax of ₹10.54 cr. [4]", "affects": ["growth", "profit", "cash"]},
            {"date": "2026-11-23", "label": "Call", "title": "Q2 earnings call",
             "text": "Screener's summary of the BSE filing reports revenue of ₹125.56 cr, up 28.92% year on year, and "
                     "H1 profit after tax of ₹20.77 cr. Check the original transcript before relying on these figures. [3]",
             "affects": ["growth", "profit"]},
        ],
        "optimism": [
            "Operating margin widened from 4.3% in FY2022 to 12.0% in FY2026. [2]",
            "Operating cash flow turned positive in FY2024 and reached 1.30× net profit in FY2026. [2]",
            "September-quarter revenue rose 28.92% year on year, according to Screener's summary of the BSE filing. [3]",
        ],
        "caution": [
            "Resin and additive prices can squeeze margins when they rise faster than customer prices.",
            "Borrowings rose from ₹53 cr (March 2026) to ₹83 cr (September 2026). [2]",
            "Cash flow was negative in FY2022 and FY2023, so one strong year should not be extrapolated.",
            "The share has only a few weeks of trading history, and early prices can swing widely.",
        ],
        "scenarios": [
            {"name": "Steady", "text": "Margins hold near FY2026 levels and cash keeps pace with profit."},
            {"name": "Stretch", "text": "Higher-specification compounds grow faster, lifting both sales and margins."},
            {"name": "Squeeze", "text": "Feedstock costs outrun customer prices, margins slip back and borrowing rises."},
        ],
        "takeaways": [
            "Better profitability, more than faster sales, drove the recent improvement.",
            "Cash lagged profit for years before catching up. Watch whether that continues.",
            "With so little trading history, chart signals deserve less weight than the business numbers.",
        ],
        "lesson_term": "operating_margin",
    },
}

STORIES["eq_technocraft_ventures"] = {
    "kicker": "Equity story · NSE: TECHNOCRAF · Public infrastructure (EPC)",
    "hook": "A public-infrastructure contractor whose sales nearly tripled in four years. "
            "The catch: cash has lagged profit, and customers are taking longer to pay.",
    "market": {"symbol": "TECHNOCRAF.NS", "label": "NSE: TECHNOCRAF", "unit": "₹ / share", "is_proxy": False,
               "subject": "Technocraft Ventures"},
    "fundamentals": {
        "basis": "Standalone, year ended March, rounded to the nearest ₹ crore",
        "source": 1,
        "rows": [
            {"year": "FY2022", "sales": 121, "operating_profit": 14, "net_profit": 6, "operating_cash_flow": -8},
            {"year": "FY2023", "sales": 179, "operating_profit": 22, "net_profit": 11, "operating_cash_flow": 24},
            {"year": "FY2024", "sales": 226, "operating_profit": 34, "net_profit": 19, "operating_cash_flow": -3},
            {"year": "FY2025", "sales": 280, "operating_profit": 49, "net_profit": 28, "operating_cash_flow": 22},
            {"year": "FY2026", "sales": 345, "operating_profit": 71, "net_profit": 43, "operating_cash_flow": 29},
        ],
        "order_book": {"value": 1393, "label": "Order book reported on the Q2 FY2027 call", "source": 2},
    },
    "chapters": [
        {"id": "business", "act": 1, "kind": "flow", "short": "What it does",
         "question": "What does Technocraft Ventures actually do?",
         "answer": "It builds public infrastructure, mostly for government customers in northern India. It plans "
                   "projects, buys materials, carries out construction and is paid as work is certified.",
         "flow": [
             ["Bids for public projects", "Most customers are government bodies."],
             ["Wins contracts", "Each award adds to the order book: work still to be done."],
             ["Executes the work", "Materials, subcontractors and delays affect the margin."],
             ["Bills and collects", "Payment can arrive well after the work is done."],
         ],
         "terms": ["order_book"]},
        {"id": "growth", "act": 2, "kind": "sales_bars", "short": "Growth",
         "question": "Is the business growing?",
         "answer": "Fast. Sales grew about 30% a year from FY2022 to FY2026, and the reported order book is about "
                   "four times FY2026 sales.",
         "key_number": {"value": "30% a year", "label": "Average sales growth, FY2022–FY2026"},
         "lesson": "For a contractor, the order book shows work already won. It becomes sales only as projects are "
                   "executed, and cancellations or delays can shrink it.",
         "terms": ["cagr", "order_book"]},
        {"id": "profit", "act": 2, "kind": "profit_margin", "short": "Profitability",
         "question": "Is it becoming more profitable?",
         "answer": "Yes. Operating margin rose every year, from 11.6% in FY2022 to 20.6% in FY2026.",
         "key_number": {"value": "20.6%", "label": "Operating margin in FY2026, up from 11.6% in FY2022"},
         "lesson": "Contract margins depend on what was agreed at bidding time and on costs during execution. "
                   "Price-escalation clauses, penalties and delays can change the margin on work already won.",
         "terms": ["operating_margin", "eps"]},
        {"id": "cash", "act": 2, "kind": "cash_vs_profit", "short": "Cash",
         "question": "Does that profit turn into cash?",
         "answer": "Not fully. Over five years, operating cash flow was about 60% of net profit, and customers took "
                   "longer to pay in FY2026.",
         "key_number": {"value": "125 days", "label": "Debtor days in FY2026, up from 76 in FY2025 [1]"},
         "extra": "Screener reports debtor days of 125 in FY2026 against 76 in FY2025. The change deserves a closer "
                  "look rather than an assumption that it will persist. [1]",
         "lesson": "When government customers take longer to approve and pay bills, a contractor can report profit "
                   "while its cash is still tied up in receivables. That gap may have to be funded with borrowing.",
         "terms": ["cash_flow", "receivable_days"]},
        {"id": "valuation", "act": 2, "kind": "valuation_lesson", "short": "Valuation",
         "question": "What is the market paying for it?",
         "answer": "Try the P/E calculation with today's price and an earnings-per-share figure from the latest "
                   "annual report.",
         "lesson": "Fast growth often comes with a higher P/E. Compare contractors only after checking cash "
                   "conversion, debt and how much of the order book is likely to be executed.",
         "terms": ["pe", "pb"]},
        {"id": "chart", "act": 3, "kind": "technical", "short": "The chart",
         "question": "What does the price chart say?",
         "answer": "The chart shows how the market has priced the growth story since trading began. It describes "
                   "the past only.",
         "terms": ["moving_average", "rsi", "volatility", "drawdown"]},
        {"id": "news", "act": 3, "kind": "timeline", "short": "What happened",
         "question": "What has happened recently?",
         "answer": "Half-year results and an earnings call added detail on profit, new awards and the order book.",
         "terms": []},
        {"id": "verdict", "act": 4, "kind": "verdict", "short": "Both sides",
         "question": "What could go right, and what could go wrong?",
         "answer": "Growth and margins are strong. Cash collection, customer concentration and execution are the "
                   "points to watch.",
         "terms": []},
        {"id": "takeaways", "act": 4, "kind": "takeaways", "short": "Takeaways",
         "question": "What should you remember?",
         "answer": "Three ideas carry the whole story.",
         "terms": []},
    ],
    "events": [
        {"date": "2026-11-14", "label": "H1", "title": "Half-year results",
         "text": "The indexed BSE release reports H1 FY2027 profit after tax of ₹21.70 cr and a sewer-line "
                 "contract. [3]", "affects": ["profit", "growth"]},
        {"date": "2026-11-23", "label": "Call", "title": "Q2 earnings call",
         "text": "Screener's index of the BSE transcript reports a ₹1,393 cr order book and a ₹196.47 cr Delhi Jal "
                 "Board award. Backlog and awarded value are not booked revenue. [2]", "affects": ["growth", "cash"]},
    ],
    "optimism": [
        "Sales grew about 30% a year from FY2022 to FY2026, and operating margin widened to 20.6%. [1]",
        "The reported order book of ₹1,393 cr is about four times FY2026 sales. [2]",
        "A ₹196.47 cr Delhi Jal Board award was reported on the Q2 call. [2]",
    ],
    "caution": [
        "Over five years, operating cash flow was about 60% of net profit, and it was negative in FY2022 and FY2024. [1]",
        "Debtor days rose from 76 in FY2025 to 125 in FY2026. [1]",
        "Most customers are government bodies in one region, so a single setback can matter more.",
        "Project delays, cost overruns or cancellations can reduce both the order book and margins.",
    ],
    "scenarios": [
        {"name": "Steady execution", "text": "Projects proceed on schedule, margins hold and collections improve."},
        {"name": "Faster growth", "text": "New awards and quicker execution lift sales while cash keeps pace."},
        {"name": "Cash squeeze", "text": "Payments slow further, borrowing rises and delays cut into margins."},
    ],
    "takeaways": [
        "Growth has been fast and margins have widened every year.",
        "Cash collection is the key question. Watch receivable days and operating cash flow.",
        "An order book is work to do, not money in the bank.",
    ],
    "lesson_term": "receivable_days",
}

STORIES["cmd_mcx_gold"] = {
    "kicker": "Commodity story · MCX GOLD · Precious metals",
    "hook": "Gold earns no profit and pays no interest, yet investors, jewellers and central banks keep buying it. "
            "Learn what moves its price in India, and why a futures contract is different from a gold coin.",
    "market": {"symbol": "GOLDBEES.NS", "label": "NSE: GOLDBEES (proxy)", "unit": "₹ / ETF unit", "is_proxy": True,
               "subject": "Gold ETF proxy (GOLDBEES)",
               "proxy_note": "Until licensed MCX data is connected, this chapter uses Nippon India ETF Gold BeES, an "
                             "exchange-traded fund that holds gold, as a stand-in for the Indian gold price. Its units, "
                             "costs and trading hours differ from MCX GOLD futures."},
    "demand": {
        "title": "Gold demand in Q3 2026, tonnes", "source": 1,
        "rows": [["Jewellery consumption (global)", 313], ["Bar and coin (global)", 268],
                 ["ETF inflows (global)", 211], ["Bar and coin (India)", 55]],
    },
    "chapters": [
        {"id": "business", "act": 1, "kind": "flow", "short": "What it is",
         "question": "What are you actually buying with MCX GOLD?",
         "answer": "A futures contract linked to the Indian gold price, not a gold bar you own. It is quoted in "
                   "rupees per 10 grams, traded in 1 kg lots and expires on a set date.",
         "flow": [
             ["Gold is mined and recycled", "Supply changes slowly."],
             ["Buyers compete for it", "Jewellers, investors, central banks and industry."],
             ["The world prices it in dollars", "Per troy ounce, in global markets."],
             ["India adds the rupee and duties", "A weaker rupee raises the local price."],
         ],
         "terms": ["quote_unit_vs_lot_size", "expiry"]},
        {"id": "demand", "act": 2, "kind": "demand_bars", "short": "Who buys",
         "question": "Who is buying gold right now?",
         "answer": "Investors were buying through funds while high prices discouraged jewellery and coin buyers.",
         "key_number": {"value": "211 t", "label": "Global gold ETF inflows in Q3 2026 [1]"},
         "lesson": "Gold has no earnings, so its 'fundamentals' are demand and supply. Different buyers react to "
                   "different things: jewellery to price, investors to rates and risk, central banks to reserves policy.",
         "terms": []},
        {"id": "drivers", "act": 2, "kind": "drivers", "short": "What moves it",
         "question": "What moves the price?",
         "answer": "Interest rates after inflation, the US dollar, the rupee and the balance of demand. None of these "
                   "relationships is fixed.",
         "drivers": [
             ["If real yields rise", "Gold pays no interest, so holding it gives up more income.", "Often a headwind"],
             ["If the US dollar strengthens", "Gold priced in dollars costs more for other buyers.", "Often a headwind"],
             ["If the rupee weakens", "More rupees are needed for the same dollar price.", "Raises the Indian price"],
             ["If uncertainty or central-bank buying rises", "Demand for a reserve asset increases.", "Often supportive"],
         ],
         "terms": ["real_yield"]},
        {"id": "contract", "act": 2, "kind": "lot_lesson", "short": "One lot",
         "question": "What does one MCX GOLD lot mean in rupees?",
         "answer": "The quote is per 10 grams, but one standard lot is 1 kilogram, which is 100 times larger.",
         "lesson": "Margin is only a fraction of the contract's exposure. Futures magnify gains and losses, and each "
                   "contract has an expiry, so long-term positions must be rolled.",
         "terms": ["quote_unit_vs_lot_size", "rollover"]},
        {"id": "chart", "act": 3, "kind": "technical", "short": "The chart",
         "question": "What does the price chart say?",
         "answer": "The chart shows how the Indian gold price has moved over the past year, using a listed gold fund "
                   "as a stand-in for MCX prices.",
         "terms": ["moving_average", "rsi", "volatility", "drawdown"]},
        {"id": "news", "act": 3, "kind": "timeline", "short": "What happened",
         "question": "What has happened recently?",
         "answer": "The latest quarterly demand report shows investment and jewellery moving in opposite directions.",
         "terms": []},
        {"id": "verdict", "act": 4, "kind": "verdict", "short": "Both sides",
         "question": "What could go right, and what could go wrong?",
         "answer": "Investment demand is a support. High prices, rates, currencies and futures leverage are the risks.",
         "terms": []},
        {"id": "takeaways", "act": 4, "kind": "takeaways", "short": "Takeaways",
         "question": "What should you remember?",
         "answer": "Three ideas carry the whole story.",
         "terms": []},
    ],
    "events": [
        {"when": "Q3 2026", "title": "Q3 2026 demand: investment strong",
         "text": "World Gold Council estimates gold ETFs added 211 tonnes in the quarter, while bar and coin demand was "
                 "268 tonnes. [1]", "affects": ["demand"]},
        {"when": "Q3 2026", "title": "Q3 2026 demand: jewellery and India weaker",
         "text": "Global jewellery consumption fell 17% year on year and Indian bar and coin demand fell 40% to 55 "
                 "tonnes. Festival timing and prices complicate comparisons. [1][3]", "affects": ["demand", "drivers"]},
    ],
    "optimism": [
        "Global gold ETFs added 211 tonnes in Q3 2026, a sign of strong investment demand. [1]",
        "A weaker rupee can lift the Indian price even when the dollar price is flat.",
        "Central-bank purchases and uncertainty can add demand for a reserve asset.",
    ],
    "caution": [
        "Jewellery consumption fell 17% and Indian bar and coin demand fell 40% year on year in Q3 2026. [1][3]",
        "Higher real yields or a stronger dollar can weigh on gold.",
        "Futures are leveraged and expire. Losses can exceed the margin deposited.",
        "Gold does not guarantee protection from losses; its price can fall for long periods.",
    ],
    "scenarios": [
        {"name": "Range-bound", "text": "Investment demand offsets weaker jewellery buying and prices drift."},
        {"name": "Renewed rise", "text": "Real yields fall or uncertainty grows, lifting investment demand."},
        {"name": "Further fall", "text": "Real yields rise and a firmer rupee lowers the local price."},
    ],
    "takeaways": [
        "Gold has no earnings. Demand, interest rates and currencies drive its price.",
        "In India, the rupee matters as much as the dollar price of gold.",
        "MCX GOLD is a leveraged futures contract with an expiry, not a gold bar you own.",
    ],
    "lesson_term": "quote_unit_vs_lot_size",
    "stats": [
        {"label": "MCX quote unit", "value": "₹ / 10 g", "note": "Standard GOLD contract"},
        {"label": "Lot size", "value": "1 kg", "note": "100 × the quoted 10 g"},
    ],
}
````

### B6a. Local schema

Adds the SQLite table `analysis_market_snapshots`. Local databases create it automatically on start-up.

Apply from the repository root: `patch -p1 --dry-run < file.diff`, then without `--dry-run`. If a hunk fails, edit by hand using the context lines.

````diff
--- a/portal/backend/database.py
+++ b/portal/backend/database.py
@@ -25,6 +25,9 @@
 CREATE TABLE IF NOT EXISTS analysis_portal_state (
     id INTEGER PRIMARY KEY CHECK (id = 1), payload TEXT NOT NULL
 );
+CREATE TABLE IF NOT EXISTS analysis_market_snapshots (
+    asset_id TEXT PRIMARY KEY, payload TEXT NOT NULL, updated_at TEXT NOT NULL
+);
 CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
 CREATE TABLE IF NOT EXISTS clients (
     id INTEGER PRIMARY KEY AUTOINCREMENT,
````

### B6b. Supabase migration

**Target:** `portal/supabase/migrations/017_analysis_market_snapshots.sql`  
Apply in Supabase **before** deploying the code (record it in TO-DO-BY-SIAM).

````sql
BEGIN;

CREATE TABLE IF NOT EXISTS public.analysis_market_snapshots (
    asset_id text PRIMARY KEY,
    payload text NOT NULL,
    updated_at text NOT NULL
);
ALTER TABLE public.analysis_market_snapshots ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.analysis_market_snapshots FROM PUBLIC, anon, authenticated;
GRANT SELECT, INSERT, UPDATE ON public.analysis_market_snapshots TO service_role;

COMMIT;
````

### B6c. Repository

Adds `get_market_snapshot(asset_id)` and `save_market_snapshot(asset_id, snapshot)` (upsert, works on SQLite and PostgreSQL).

Apply from the repository root: `patch -p1 --dry-run < file.diff`, then without `--dry-run`. If a hunk fails, edit by hand using the context lines.

````diff
--- a/portal/backend/analysis_repository.py
+++ b/portal/backend/analysis_repository.py
@@ -242,3 +242,22 @@
     for asset_id, articles in updates.items():
         news[asset_id] = {"checked_at": utc_now_iso(), "articles": articles}
     _save_state(state)
+
+
+def get_market_snapshot(asset_id: str) -> Optional[dict[str, Any]]:
+    row = get_db().execute(
+        "SELECT payload, updated_at FROM analysis_market_snapshots WHERE asset_id = ?", (asset_id,)
+    ).fetchone()
+    if not row:
+        return None
+    snapshot = json.loads(row["payload"])
+    snapshot["updated_at"] = str(row["updated_at"])
+    return snapshot
+
+
+def save_market_snapshot(asset_id: str, snapshot: dict[str, Any]) -> None:
+    get_db().execute(
+        "INSERT INTO analysis_market_snapshots (asset_id, payload, updated_at) VALUES (?, ?, ?) "
+        "ON CONFLICT (asset_id) DO UPDATE SET payload = excluded.payload, updated_at = excluded.updated_at",
+        (asset_id, json.dumps(snapshot), utc_now_iso()),
+    )
````

### B6d. Market snapshot adapter

**Target:** `portal/backend/analysis_market.py`  
Called only by the daily job and the admin button. It fetches one year of daily candles with the portal's existing Yahoo client, drops today's candle before 15:45 IST, builds the technical snapshot and stores it.

````python
"""Refresh stored price snapshots for research stories. Called by the scheduler or an admin, never by page views."""
from __future__ import annotations

from datetime import datetime, time, timedelta, timezone
from typing import Any, Optional

from portal.backend import analysis_repository as repo
from portal.backend.prices import fetch_stock_candles
from portal.backend.research_stories import STORIES
from stock_analysis.calculations.technicals import build_technical_snapshot

IST = timezone(timedelta(hours=5, minutes=30))
SESSION_CLOSE = time(15, 45)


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
````

### B7. Analysis routes (full replacement)

**Target:** `portal/backend/analysis_routes.py`  
Changes from the current file: imports for stories and fundamentals; `sparkline_points()`; `client_access_enabled()` (setting `analysis_client_access`); the access check allows clients only when it is on; the library passes stories, snapshots and sparklines; detail renders `analysis/story.html` from the **stored** snapshot when a story exists and otherwise falls back to `detail.html`; the daily update also refreshes snapshots and reports `market_refreshed` and `market_failed`; new admin route `POST /analysis/admin/assets/<asset_id>/refresh-market`.

````python
"""Flask routes for the private Analysis & Learning portal."""
from __future__ import annotations

import json
from typing import Optional
from pathlib import Path

from functools import wraps
from flask import Blueprint, abort, jsonify, redirect, render_template, request, session, url_for

from portal.backend import analysis_repository as repo
from portal.backend.research_profiles import RESEARCH_PROFILES
from portal.backend.research_stories import ACTS, STORIES
from stock_analysis.calculations.fundamentals import build_fundamental_story
from stock_analysis.learning import (
    evaluate_calculator,
    evaluate_concept_check,
    get_glossary_entry,
    list_glossary_entries,
    pick_daily_concept,
)

analysis_bp = Blueprint("analysis", __name__, url_prefix="/analysis")


def _current_principal() -> tuple[Optional[str], Optional[str]]:
    if session.get("admin"):
        return ("admin", str(session.get("admin_user", "admin")))
    if session.get("client_id"):
        return ("client", str(session.get("client_id")))
    return (None, None)


def sparkline_points(snapshot: Optional[dict], width: int = 120, height: int = 36, samples: int = 60) -> str:
    closes = (snapshot or {}).get("series", {}).get("close") or []
    if len(closes) < 2:
        return ""
    step = max(1, len(closes) // samples)
    values = closes[::step] + ([closes[-1]] if (len(closes) - 1) % step else [])
    low, high = min(values), max(values)
    span = (high - low) or 1
    return " ".join(
        f"{i / (len(values) - 1) * width:.1f},{height - 2 - (v - low) / span * (height - 4):.1f}" for i, v in enumerate(values)
    )


def client_access_enabled() -> bool:
    from portal.backend.web import setting
    return setting("analysis_client_access", "off") == "on"


def admin_or_client_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        ptype, pid = _current_principal()
        if not ptype or not pid:
            if request.path.startswith("/analysis/api/"):
                abort(401, description="Authentication required.")
            return redirect(url_for("login", next=request.path))
        if ptype != "admin" and not client_access_enabled():
            abort(403, description="Research stories are not available to clients yet.")
        return function(*args, **kwargs)
    return wrapper


def admin_only_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        ptype, _ = _current_principal()
        if ptype != "admin":
            abort(403, description="Administrator access required.")
        return function(*args, **kwargs)
    return wrapper


@analysis_bp.route("", methods=["GET"])
@analysis_bp.route("/", methods=["GET"])
@admin_or_client_required
def analysis_index():
    ptype, pid = _current_principal()
    is_admin = ptype == "admin"
    items = repo.list_assets(include_drafts=is_admin)
    requests_list = repo.list_research_requests(client_id=None if is_admin else pid)
    progress = repo.get_learning_progress(ptype, pid)
    snapshots = {item["asset"]["asset_id"]: repo.get_market_snapshot(item["asset"]["asset_id"]) for item in items}
    return render_template(
        "analysis/index.html",
        stories=STORIES,
        snapshots=snapshots,
        sparklines={asset_id: sparkline_points(snap) for asset_id, snap in snapshots.items()},
        items=items,
        requests_list=requests_list,
        is_admin=is_admin,
        saved_count=sum(1 for p in progress.values() if p.saved_at),
        research_profiles=RESEARCH_PROFILES,
        active_nav="analysis",
    )


@analysis_bp.route("/<asset_id>", methods=["GET"])
@admin_or_client_required
def analysis_detail(asset_id: str):
    ptype, pid = _current_principal()
    is_admin = ptype == "admin"
    bundle = repo.get_asset_bundle(asset_id, include_drafts=is_admin)
    if not bundle:
        abort(404, description="Analysis report not found or not published.")
    progress = repo.get_learning_progress(ptype, pid)
    daily_concept = pick_daily_concept(bundle["asset"]["asset_type"], progress)
    glossary_terms = [e.to_dict() for e in list_glossary_entries(bundle["asset"]["asset_type"])]
    story = STORIES.get(asset_id)
    if story:
        rows = story.get("fundamentals", {}).get("rows")
        fundamentals = build_fundamental_story(rows, subject=bundle["asset"]["name"]) if rows else None
        market = repo.get_market_snapshot(asset_id)
        terms = {e.term_id: e.to_dict() for e in list_glossary_entries()}
        return render_template(
            "analysis/story.html", bundle=bundle, research=RESEARCH_PROFILES.get(asset_id), story=story, acts=ACTS,
            fundamentals=fundamentals, market=market, terms=terms, is_admin=is_admin,
            asset_options=[item["asset"] for item in repo.list_assets(include_drafts=is_admin)],
            daily_concept=daily_concept.to_dict() if daily_concept else None, active_nav="analysis",
        )
    return render_template(
        "analysis/detail.html",
        bundle=bundle,
        research=RESEARCH_PROFILES.get(asset_id),
        asset_options=[item["asset"] for item in repo.list_assets(include_drafts=is_admin)],
        is_admin=is_admin,
        daily_concept=daily_concept.to_dict() if daily_concept else None,
        glossary_terms=glossary_terms,
        progress={k: v.to_dict() for k, v in progress.items()},
        active_nav="analysis",
    )


@analysis_bp.route("/glossary", methods=["GET"])
@admin_or_client_required
def analysis_glossary():
    ptype, pid = _current_principal()
    progress = repo.get_learning_progress(ptype, pid)
    entries = [e.to_dict() for e in list_glossary_entries()]
    return render_template(
        "analysis/glossary.html",
        entries=entries,
        progress={k: v.to_dict() for k, v in progress.items()},
        is_admin=(ptype == "admin"),
        active_nav="analysis",
    )


@analysis_bp.route("/requests", methods=["POST"])
@admin_or_client_required
def submit_research_request():
    ptype, pid = _current_principal()
    asset_text = (request.form.get("asset_text") or "").strip()
    note = (request.form.get("note") or "").strip()
    if not asset_text:
        abort(400, description="Asset name or symbol is required.")
    repo.create_research_request(client_id=pid, asset_text=asset_text, note=note)
    return redirect(url_for("analysis.analysis_index"))


@analysis_bp.route("/admin/requests/<request_id>/decision", methods=["POST"])
@admin_only_required
def decide_research_request(request_id: str):
    status = (request.form.get("status") or "").strip()
    decision = (request.form.get("admin_decision") or "").strip()
    updated = repo.decide_research_request(request_id, status=status, admin_decision=decision)
    if not updated:
        abort(404, description="Research request not found.")
    return redirect(url_for("analysis.analysis_index"))


@analysis_bp.route("/admin/reports/<report_id>/publish", methods=["POST"])
@admin_only_required
def publish_report(report_id: str):
    pub_state = (request.form.get("publication_state") or "published").strip()
    repo.set_report_publication(report_id, pub_state)
    next_url = request.form.get("next") or url_for("analysis.analysis_index")
    return redirect(next_url)


@analysis_bp.route("/api/glossary/<term_id>", methods=["GET"])
@admin_or_client_required
def api_get_glossary(term_id: str):
    ptype, pid = _current_principal()
    entry = get_glossary_entry(term_id)
    if not entry:
        return jsonify({"error": "Glossary term not found"}), 404
    prog = repo.upsert_learning_progress(ptype, pid, term_id, viewed=True)
    return jsonify({"entry": entry.to_dict(), "progress": prog})


@analysis_bp.route("/api/learning/progress", methods=["POST"])
@admin_or_client_required
def api_save_learning_progress():
    ptype, pid = _current_principal()
    data = request.get_json(silent=True) or {}
    term_id = str(data.get("term_id") or "").strip()
    if not get_glossary_entry(term_id):
        return jsonify({"error": "Unknown term_id"}), 400
    saved = data.get("saved")
    prog = repo.upsert_learning_progress(
        ptype,
        pid,
        term_id,
        viewed=bool(data.get("viewed", True)),
        saved=saved if isinstance(saved, bool) else None,
    )
    return jsonify({"progress": prog})


@analysis_bp.route("/api/learning/check", methods=["POST"])
@admin_or_client_required
def api_check_concept():
    ptype, pid = _current_principal()
    data = request.get_json(silent=True) or {}
    term_id = str(data.get("term_id") or "").strip()
    if not get_glossary_entry(term_id):
        return jsonify({"error": "Unknown term_id"}), 400
    selected_index = int(data.get("selected_index", -1))
    prior = repo.get_learning_progress(ptype, pid).get(term_id)
    prior_stage = prior.review_stage if prior else 0
    result = evaluate_concept_check(term_id, selected_index, prior_stage=prior_stage)
    prog = repo.upsert_learning_progress(
        ptype,
        pid,
        term_id,
        viewed=True,
        attempted=True,
        answered_correctly=result["correct"],
        next_review_at=result["next_review_at"],
        review_stage=result["review_stage"],
    )
    return jsonify({"result": result, "progress": prog})


@analysis_bp.route("/api/learning/calculate", methods=["POST"])
@admin_or_client_required
def api_calculate_term():
    data = request.get_json(silent=True) or {}
    kind = str(data.get("kind") or "").strip()
    inputs = data.get("inputs") or {}
    return jsonify(evaluate_calculator(kind, inputs))


@analysis_bp.route("/api/daily-update", methods=["POST"])
def api_daily_update():
    """Refresh public discovery links for published assets."""
    import httpx
    from portal.backend.security import has_cron_credential
    from stock_analysis.providers.public_data import NEWS_QUERIES, discover_news

    if not session.get("admin") and not has_cron_credential():
        abort(401, description="Unauthorized daily update invocation.")
    updates = {}
    failed = []
    for item in repo.list_assets():
        asset_id = item["asset"]["asset_id"]
        if asset_id not in NEWS_QUERIES:
            continue
        try:
            updates[asset_id] = discover_news(asset_id)
        except (httpx.HTTPError, ValueError):
            failed.append(asset_id)
    repo.save_public_news(updates)
    from portal.backend.analysis_market import refresh_market_snapshot
    refreshed, market_failed = [], []
    for item in repo.list_assets():
        asset_id = item["asset"]["asset_id"]
        if asset_id not in STORIES:
            continue
        try:
            refresh_market_snapshot(asset_id)
            refreshed.append(asset_id)
        except (httpx.HTTPError, ValueError):
            market_failed.append(asset_id)
    status = 503 if (failed or market_failed) and not (updates or refreshed) else 200
    return jsonify(completed=len(updates), failed=failed, market_refreshed=refreshed, market_failed=market_failed), status


@analysis_bp.route("/admin/assets/<asset_id>/refresh-market", methods=["POST"])
@admin_only_required
def refresh_market(asset_id: str):
    import httpx
    from flask import flash
    from portal.backend.analysis_market import refresh_market_snapshot
    if asset_id not in STORIES:
        abort(404)
    try:
        refresh_market_snapshot(asset_id)
        flash("Market data refreshed.", "success")
    except (httpx.HTTPError, ValueError) as exc:
        flash(f"Market data could not be refreshed: {exc}", "error")
    return redirect(url_for("analysis.analysis_detail", asset_id=asset_id))
````

### B8a. Story page template

**Target:** `portal/templates/analysis/story.html`  

````jinja
{% extends "base.html" if is_admin else "analysis/_reader.html" %}
{% from "_macros.html" import csrf, icon with context %}
{% block breadcrumb %}Research stories{% endblock %}
{% block title %}{{ bundle.asset.name }} · Research story{% endblock %}
{% block extra_head %}
<link rel="stylesheet" href="{{ url_for('static', filename='analysis.css', v=8) }}">
<link rel="stylesheet" href="{{ url_for('static', filename='analysis-story.css', v=1) }}">
{% endblock %}

{% macro money(value) -%}₹{{ '{:,.2f}'.format(value) }}{%- endmacro %}
{% macro human(iso) -%}{{ iso[8:10]|int }} {{ ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][iso[5:7]|int - 1] }} {{ iso[:4] }}{%- endmacro %}
{% macro term_chips(ids) -%}
  {% set known = ids|select('in', terms)|list %}
  {% if known %}
  <div class="story-terms"><span>Learn the terms</span>
    {% for t in known %}<button type="button" class="term-chip" data-term-id="{{ t }}">{{ terms[t].term }}</button>{% endfor %}
  </div>
  {% endif %}
{%- endmacro %}

{% block content %}
{% set asset = bundle.asset %}
{% set chapters = story.chapters %}
{% set roman = {1: 'I', 2: 'II', 3: 'III', 4: 'IV'} %}
{% set change = market.returns.since_start if market and market.returns else None %}
<div class="story" data-story="{{ asset.asset_id }}">
  <div class="story-progress" aria-hidden="true"><span id="story-progress-bar"></span></div>

  <header class="story-hero">
    <nav class="story-crumbs" aria-label="Breadcrumb"><a href="{{ url_for('analysis.analysis_index') }}">Research stories</a><span aria-hidden="true">/</span><span>{{ asset.name }}</span></nav>
    <p class="story-kicker">{{ story.kicker }}</p>
    <h1>{{ asset.name }}</h1>
    <p class="story-hook">{{ story.hook }}</p>
    <p class="story-meta">Reviewed {{ research.reviewed }} · {{ chapters|length }} chapters · Educational content, not investment advice</p>
    {% if is_admin %}
    <form method="post" action="{{ url_for('analysis.refresh_market', asset_id=asset.asset_id) }}" class="story-admin">
      {{ csrf() }}
      <span>Market data {{ ('updated ' ~ (market.updated_at|ist('full'))) if market else 'not loaded yet' }}</span>
      <button class="btn btn-sm" type="submit">Refresh market data</button>
    </form>
    {% endif %}

    <dl class="story-stats">
      {% if market and market.last %}
      <div><dt>Latest close{{ " (proxy)" if story.market.is_proxy }}</dt><dd class="tabular">{{ money(market.last.close) }}</dd><small>{{ human(market.last.date) }} · {{ story.market.label }}</small></div>
      <div><dt>{{ 'Past year' if market.sessions >= 240 else 'Since first session' }}</dt><dd class="tabular {{ 'pos' if change and change > 0 else 'neg' if change and change < 0 }}">{{ '%+.1f'|format(change) }}%</dd><small>{{ market.sessions }} sessions since {{ human(market.first.date) }}</small></div>
      {% endif %}
      {% for st in story.stats or [] %}
      <div><dt>{{ st.label }}</dt><dd class="tabular">{{ st.value }}</dd><small>{{ st.note }}</small></div>
      {% endfor %}
      {% if fundamentals %}
      <div><dt>Sales growth</dt><dd class="tabular">{{ '%.0f'|format(fundamentals.sales_cagr_pct) }}% a year</dd><small>{{ fundamentals.years[0] }}–{{ fundamentals.years[-1] }}</small></div>
      <div><dt>Operating margin</dt><dd class="tabular">{{ '%.1f'|format(fundamentals.operating_margin_pct[-1]) }}%</dd><small>{{ fundamentals.years[-1] }}, from {{ '%.1f'|format(fundamentals.operating_margin_pct[0]) }}%</small></div>
      {% endif %}
    </dl>

    {% if not market %}
    <p class="story-empty">Price charts appear after the next daily market update.</p>
    {% endif %}
    {% if market and market.series %}
    <figure class="story-hero-figure">
      <div id="story-hero-chart" class="story-lwc story-lwc-hero" role="img"
           aria-label="Daily closing price of {{ story.market.subject }} from {{ human(market.first.date) }} to {{ human(market.last.date) }}, {{ '%+.1f'|format(change) }}% overall."></div>
      <figcaption>Daily closing prices, {{ story.market.unit }}. Green shading is above the first close, red below.{% if story.events|selectattr('date')|list %} Dots mark the developments in chapter {{ (chapters|map(attribute='id')|list).index('news') + 1 }}.{% endif %} Source: {{ market.source }}, end of day.</figcaption>
    </figure>
    {% endif %}
  </header>

  <div class="story-layout">
    <nav class="story-toc" aria-label="Chapters">
      <p class="story-toc-title">In this story</p>
      {% for act_no, act_name in acts.items() %}
        {% set act_chapters = chapters|selectattr('act', 'equalto', act_no)|list %}
        {% if act_chapters %}
        <p class="story-toc-act">{{ roman[act_no] }} · {{ act_name }}</p>
        <ol>
          {% for ch in act_chapters %}
          <li><a href="#{{ ch.id }}" data-toc-link="{{ ch.id }}"><span class="story-toc-num">{{ (chapters|map(attribute='id')|list).index(ch.id) + 1 }}</span>{{ ch.short }}</a></li>
          {% endfor %}
        </ol>
        {% endif %}
      {% endfor %}
    </nav>

    <article class="story-body">
      {% for ch in chapters %}
      {% if loop.first or ch.act != chapters[loop.index0 - 1].act %}
      <div class="story-act">
        <span>Act {{ roman[ch.act] }}</span>
        <h2>{{ acts[ch.act] }}</h2>
      </div>
      {% endif %}
      <section class="story-chapter" id="{{ ch.id }}" aria-labelledby="{{ ch.id }}-title" data-chapter="{{ ch.id }}">
        <p class="story-chapter-kicker">Chapter {{ loop.index }}</p>
        <h3 id="{{ ch.id }}-title">{{ ch.question }}</h3>
        <p class="story-answer">{{ ch.answer }}</p>
        {% if ch.key_number %}
        <div class="story-key-number"><strong class="tabular">{{ ch.key_number.value }}</strong><span>{{ ch.key_number.label }}</span></div>
        {% endif %}

        {% if ch.kind == 'flow' %}
          <ol class="story-flow">
            {% for title, detail in ch.flow %}
            <li><span class="story-flow-step">{{ loop.index }}</span><div><strong>{{ title }}</strong><p>{{ detail }}</p></div></li>
            {% endfor %}
          </ol>
          <p class="story-text">{{ research.why }}</p>

        {% elif ch.kind == 'sales_bars' and fundamentals %}
          <figure class="story-figure">
            <figcaption class="story-figure-title">Sales, ₹ crore</figcaption>
            <div class="story-svg" data-chart="sales" role="img" aria-label="Sales by year: {% for y in fundamentals.years %}{{ y }} ₹{{ fundamentals.sales[loop.index0] }} crore{{ ', ' if not loop.last }}{% endfor %}."></div>
            <figcaption class="story-source">{{ story.fundamentals.basis }}. Source [{{ story.fundamentals.source }}].</figcaption>
          </figure>
          <p class="story-text">{{ fundamentals.notes[0].text }}</p>

        {% elif ch.kind == 'profit_margin' and fundamentals %}
          <div class="story-figure-pair">
            <figure class="story-figure">
              <figcaption class="story-figure-title">Operating margin, %</figcaption>
              <div class="story-svg" data-chart="margin" role="img" aria-label="Operating margin by year: {% for y in fundamentals.years %}{{ y }} {{ fundamentals.operating_margin_pct[loop.index0] }}%{{ ', ' if not loop.last }}{% endfor %}."></div>
            </figure>
            <figure class="story-figure">
              <figcaption class="story-figure-title">Net profit, ₹ crore</figcaption>
              <div class="story-svg" data-chart="profit" role="img" aria-label="Net profit by year: {% for y in fundamentals.years %}{{ y }} ₹{{ fundamentals.net_profit[loop.index0] }} crore{{ ', ' if not loop.last }}{% endfor %}."></div>
            </figure>
          </div>
          <p class="story-source">{{ story.fundamentals.basis }}. Source [{{ story.fundamentals.source }}].</p>
          <p class="story-text">{{ fundamentals.notes[1].text }}</p>

        {% elif ch.kind == 'cash_vs_profit' and fundamentals %}
          <figure class="story-figure">
            <figcaption class="story-figure-title">Net profit and operating cash flow, ₹ crore</figcaption>
            <div class="story-legend"><span class="story-swatch swatch-profit"></span>Net profit<span class="story-swatch swatch-cash"></span>Operating cash flow</div>
            <div class="story-svg" data-chart="cash" role="img" aria-label="Net profit versus operating cash flow by year: {% for y in fundamentals.years %}{{ y }} profit ₹{{ fundamentals.net_profit[loop.index0] }} crore, cash ₹{{ fundamentals.operating_cash_flow[loop.index0] }} crore{{ '; ' if not loop.last }}{% endfor %}."></div>
            <figcaption class="story-source">{{ story.fundamentals.basis }}. Source [{{ story.fundamentals.source }}].</figcaption>
          </figure>
          <p class="story-text">{{ fundamentals.notes[2].text }}</p>
          {% if ch.extra %}<p class="story-text">{{ ch.extra }}</p>{% endif %}

        {% elif ch.kind == 'valuation_lesson' %}
          <div class="story-calc story-pe" data-price="{{ market.last.close if market and market.last else '' }}">
            <p class="story-calc-title">Try it: P/E at the latest close</p>
            <p class="story-calc-formula">P/E = share price ÷ earnings per share (EPS)</p>
            <label for="story-eps">Illustrative EPS <output id="story-eps-out" for="story-eps">₹10</output></label>
            <input id="story-eps" type="range" min="1" max="40" step="0.5" value="10">
            <p class="story-calc-result" aria-live="polite"><span id="story-pe-sentence"></span></p>
            <p class="story-calc-note">The EPS here is an example. Use the figure from the latest annual report to see the actual P/E.</p>
          </div>


        {% elif ch.kind == 'demand_bars' and story.demand %}
          <figure class="story-figure">
            <figcaption class="story-figure-title">{{ story.demand.title }}</figcaption>
            <div class="story-svg" data-chart="demand" role="img" aria-label="{% for label, value in story.demand.rows %}{{ label }} {{ value }} tonnes{{ ', ' if not loop.last }}{% endfor %}."></div>
            <figcaption class="story-source">Quarterly demand estimates, not a price forecast. Source [{{ story.demand.source }}].</figcaption>
          </figure>

        {% elif ch.kind == 'drivers' %}
          <div class="story-drivers">
            {% for cause, mechanism, effect in ch.drivers %}
            <article><p class="story-driver-if">{{ cause }}</p><p>{{ mechanism }}</p><span class="story-driver-effect">{{ effect }}</span></article>
            {% endfor %}
          </div>

        {% elif ch.kind == 'lot_lesson' %}
          <div class="story-calc story-lot">
            <p class="story-calc-title">Try it: what a price move means for one lot</p>
            <p class="story-calc-formula">Change in contract value = move per 10 g × 100 × lots</p>
            <label for="story-move">Price move per 10 g <output id="story-move-out" for="story-move">₹100</output></label>
            <input id="story-move" type="range" min="10" max="2000" step="10" value="100">
            <label for="story-lots">Lots <output id="story-lots-out" for="story-lots">1</output></label>
            <input id="story-lots" type="range" min="1" max="5" step="1" value="1">
            <p class="story-calc-result" aria-live="polite"><span id="story-lot-sentence"></span></p>
            <p class="story-calc-note">Before brokerage, taxes and other costs. Margin rules come from the exchange and your broker.</p>
          </div>

        {% elif ch.kind == 'technical' and market %}
          {% if story.market.proxy_note %}<aside class="story-caveat"><strong>About this chart.</strong> {{ story.market.proxy_note }}</aside>{% endif %}
          <figure class="story-figure story-figure-wide">
            <div class="story-legend">
              <span class="story-swatch swatch-candle"></span>Daily candles
              <span class="story-swatch swatch-sma20"></span>20-day average
              {% if market.sma50 %}<span class="story-swatch swatch-sma50"></span>50-day average{% endif %}
              <span class="story-swatch swatch-volume"></span>Volume
            </div>
            <div id="story-tech-chart" class="story-lwc story-lwc-tech" role="img" aria-label="Candlestick chart with moving averages and volume for {{ story.market.subject }}."></div>
            <p class="story-figure-title story-rsi-title">RSI (14), 0–100</p>
            <div id="story-rsi-chart" class="story-lwc story-lwc-rsi" role="img" aria-label="RSI {{ '%.0f'|format(market.rsi14) if market.rsi14 is not none else 'unavailable' }}."></div>
            <figcaption class="story-source">{{ story.market.unit }} · {{ market.sessions }} sessions · {{ market.source }}. Drag or pinch to explore.</figcaption>
          </figure>
          <div class="story-readings">
            {% for item in market.narrative %}
            <article class="story-reading"><h4>{{ item.title }}</h4><p>{{ item.text }}</p></article>
            {% endfor %}
          </div>
          {% if market.limitations %}
          <aside class="story-caveat"><strong>Read with care.</strong>{% for line in market.limitations %} {{ line }}{% endfor %}</aside>
          {% endif %}

        {% elif ch.kind == 'timeline' %}
          <ol class="story-timeline">
            {% if market and market.first and market.sessions < 240 %}
            <li><time datetime="{{ market.first.date }}">{{ human(market.first.date) }}</time><div><strong>First session in our price history</strong><p>Daily price data for {{ story.market.subject }} begins here.</p></div></li>
            {% endif %}
            {% for ev in story.events %}
            <li>{% if ev.date %}<time datetime="{{ ev.date }}">{{ human(ev.date) }}</time>{% else %}<span class="story-when">{{ ev.when }}</span>{% endif %}<div><strong>{{ ev.title }}</strong><p>{{ ev.text }}</p>
              {% if ev.affects %}<p class="story-affects">Connects to {% for a in ev.affects %}<a href="#{{ a }}">{{ (chapters|selectattr('id', 'equalto', a)|first).short }}</a>{{ ', ' if not loop.last }}{% endfor %}</p>{% endif %}
            </div></li>
            {% endfor %}
          </ol>
          {% if bundle.public_news and bundle.public_news.articles %}
          <details class="story-more"><summary>Automatically discovered links ({{ bundle.public_news.articles|length }})</summary>
            <p class="story-source">Found by GDELT, last checked {{ bundle.public_news.checked_at|ist('full') }}. Unverified and possibly irrelevant.</p>
            <ul>{% for a in bundle.public_news.articles %}<li><a href="{{ a.url }}" target="_blank" rel="noopener noreferrer">{{ a.title }}</a></li>{% endfor %}</ul>
          </details>
          {% endif %}

        {% elif ch.kind == 'verdict' %}
          <div class="story-sides">
            <section class="story-side story-side-up"><h4>Reasons for optimism</h4><ul>{% for line in story.optimism %}<li>{{ line }}</li>{% endfor %}</ul></section>
            <section class="story-side story-side-down"><h4>Reasons for caution</h4><ul>{% for line in story.caution %}<li>{{ line }}</li>{% endfor %}</ul></section>
          </div>
          <h4 class="story-subhead">Three ways the next year could unfold</h4>
          <div class="story-scenarios">
            {% for s in story.scenarios %}<article><strong>{{ s.name }}</strong><p>{{ s.text }}</p></article>{% endfor %}
          </div>
          <p class="story-source">Scenarios describe possibilities to watch, not predictions or price targets.</p>
          {% if is_admin and bundle.forecasts %}
          <details class="story-more story-admin-model">
            <summary>Sample scenario model (admins only, unvalidated)</summary>
            <p class="story-source">Fixture scenarios from the development model. They are hidden from clients until a validated model replaces them.</p>
            <div class="horizon-tabs" role="group" aria-label="Forecast horizons">
              {% for h in ['1w', '1m', '3m', '6m', '1y'] %}<button type="button" class="horizon-btn {% if h == '1m' %}active{% endif %}" data-horizon="{{ h }}" aria-pressed="{{ 'true' if h == '1m' else 'false' }}">{{ h|upper }}</button>{% endfor %}
            </div>
            <div id="forecast-chart-container" class="forecast-chart-box" role="img" data-history-label="Sample" aria-describedby="forecast-chart-caption"></div>
            <div id="forecast-unavailable-banner" class="analysis-empty-banner" hidden></div>
            <div class="scenario-cards" id="scenario-cards"></div>
            <p id="forecast-chart-caption" class="analysis-chart-caption">Sample prices and scenarios, not market data or validated predictions.</p>
            <table class="data-table" id="forecast-data-table"><thead><tr><th>Series</th><th>Date</th><th>Value</th><th>Status</th></tr></thead><tbody></tbody></table>
          </details>
          {% endif %}
          <h4 class="story-subhead">What would change the view</h4>
          <p class="story-text">{{ research.watch }}</p>

        {% elif ch.kind == 'takeaways' %}
          <ol class="story-takeaways">{% for line in story.takeaways %}<li>{{ line }}</li>{% endfor %}</ol>
          {% if story.lesson_term and story.lesson_term in terms %}
          <div class="story-lesson-card">
            <p class="story-chapter-kicker">Concept to master today</p>
            <h4>{{ terms[story.lesson_term].term }}</h4>
            <p>{{ terms[story.lesson_term].short_definition }}</p>
            <button type="button" class="btn btn-primary term-chip" data-term-id="{{ story.lesson_term }}">Open the lesson and check</button>
            <a class="btn" href="{{ url_for('analysis.analysis_glossary') }}">My vocabulary</a>
          </div>
          {% endif %}
        {% endif %}

        {% if ch.lesson %}
        <aside class="story-idea"><p class="story-idea-label">The idea</p><p>{{ ch.lesson }}</p></aside>
        {% endif %}
        {{ term_chips(ch.terms) }}
        {% if not loop.last %}
        <a class="story-next" href="#{{ chapters[loop.index].id }}">Next · {{ chapters[loop.index].question }}<span aria-hidden="true">→</span></a>
        {% endif %}
      </section>
      {% endfor %}

      <section class="story-sources" aria-labelledby="sources-title">
        <h2 id="sources-title">Sources and method</h2>
        <p>This story is an editorial snapshot reviewed {{ research.reviewed }}. Annual figures are rounded and come from a third-party compilation; check company filings for authoritative numbers. Price descriptions are calculated from end-of-day data and describe the past only.</p>
        <ol>{% for number, label, url in research.sources %}<li><a href="{{ url }}" target="_blank" rel="noopener noreferrer">{{ label }}</a></li>{% endfor %}</ol>
      </section>
    </article>
  </div>
</div>

<dialog id="glossary-dialog" class="analysis-dialog" aria-labelledby="glossary-dialog-title">
  <div class="analysis-dialog-head">
    <h3 id="glossary-dialog-title">Term</h3>
    <button type="button" id="glossary-close-btn" class="btn btn-sm" aria-label="Close">Close</button>
  </div>
  <div id="glossary-dialog-body"></div>
</dialog>

<script type="application/json" id="story-data">{{ {
  'fundamentals': fundamentals,
  'market': {'series': market.series, 'first': market.first, 'unit': story.market.unit} if market else None,
  'events': story.get('events', []), 'demand': story.get('demand'),
  'subject': story.market.subject
}|tojson }}</script>
{% if is_admin and bundle.forecasts %}
<script nonce="{{ g.csp_nonce }}">window.__ANALYSIS_BUNDLE__ = {{ {'asset': bundle.asset, 'series': bundle.series, 'quotes': bundle.quotes, 'forecasts': bundle.forecasts}|tojson }};</script>
<script src="{{ url_for('static', filename='analysis-forecast.js', v=1) }}"></script>
{% endif %}
<script src="{{ url_for('static', filename='lightweight-charts.js') }}"></script>
<script src="{{ url_for('static', filename='analysis-story.js', v=1) }}"></script>
<script src="{{ url_for('static', filename='analysis-glossary.js', v=1) }}"></script>
{% endblock %}
````

### B8b. Reader shell for clients

**Target:** `portal/templates/analysis/_reader.html`  
Story, library and vocabulary pages use `{% extends "base.html" if is_admin else "analysis/_reader.html" %}`.

````jinja
{% extends "base.html" %}
{% from "_macros.html" import icon, brand %}
{% block body_class %}reader-body{% endblock %}
{% block shell %}
<header class="reader-topbar">
  <a class="reader-back" href="{{ url_for('client_portal') }}">{{ icon('arrow-left', 16) }}<span>My portfolio</span></a>
  <a class="reader-brand" href="{{ url_for('analysis.analysis_index') }}" aria-label="Research stories">{{ brand() }}</a>
  <div class="reader-actions">{% include "_theme_toggle.html" %}</div>
</header>
<main id="main" class="reader-main">
  {% include "_flashes.html" %}
  {% block content %}{% endblock %}
  <footer class="reader-footer">Educational research. Not investment advice.</footer>
</main>
{% endblock %}
````

### B8c. Story library (full replacement)

**Target:** `portal/templates/analysis/index.html`  

````jinja
{% extends "base.html" if is_admin else "analysis/_reader.html" %}
{% from "_macros.html" import csrf with context %}
{% block title %}Research stories{% endblock %}
{% block breadcrumb %}Research stories{% endblock %}
{% block extra_head %}
<link rel="stylesheet" href="{{ url_for('static', filename='analysis.css', v=8) }}">
<link rel="stylesheet" href="{{ url_for('static', filename='analysis-story.css', v=1) }}">
{% endblock %}

{% block content %}
<div class="story library">
  <header class="library-hero">
    <p class="story-kicker">Research stories</p>
    <h1>Learn the market one story at a time</h1>
    <p class="story-hook">Each story follows a business or a commodity from what it does, through its numbers and its price chart, to what could go right or wrong.</p>
    <div class="library-actions"><a class="btn" href="{{ url_for('analysis.analysis_glossary') }}">My vocabulary · {{ saved_count }} saved</a></div>
  </header>

  <section class="library-grid" aria-label="Stories">
    {% for item in items %}
    {% set asset = item.asset %}
    {% set story = stories.get(asset.asset_id) %}
    {% set snap = snapshots.get(asset.asset_id) %}
    <article class="story-card">
      <a class="story-card-link" href="{{ url_for('analysis.analysis_detail', asset_id=asset.asset_id) }}">
        <p class="story-kicker">{{ story.kicker if story else asset.exchange }}</p>
        <h2>{{ asset.name }}</h2>
        <p class="story-card-hook">{{ story.hook if story else (item.report.summary if item.report else '') }}</p>
        {% if sparklines.get(asset.asset_id) %}
        <svg class="story-spark" viewBox="0 0 120 36" preserveAspectRatio="none" aria-hidden="true"><polyline points="{{ sparklines[asset.asset_id] }}"/></svg>
        {% endif %}
        <dl class="story-card-stats">
          {% if snap %}
          <div><dt>Latest close{{ ' (proxy)' if snap.is_proxy }}</dt><dd class="tabular">₹{{ '{:,.2f}'.format(snap.last.close) }}</dd></div>
          <div><dt>{{ 'Past year' if snap.sessions >= 240 else 'Since first session' }}</dt><dd class="tabular {{ 'pos' if snap.returns.since_start > 0 else 'neg' }}">{{ '%+.1f'|format(snap.returns.since_start) }}%</dd></div>
          {% endif %}
          {% if story %}<div><dt>Chapters</dt><dd>{{ story.chapters|length }}</dd></div>{% endif %}
        </dl>
        <span class="story-card-cta">Read the story <span aria-hidden="true">→</span></span>
      </a>
      <p class="story-card-progress" data-progress-for="{{ asset.asset_id }}" data-total="{{ story.chapters|length if story else 0 }}"></p>
      {% if is_admin and item.report and item.report.publication_state != 'published' %}<span class="badge badge-amber">{{ item.report.publication_state }}</span>{% endif %}
    </article>
    {% else %}
    <p class="story-empty">No stories are published yet.</p>
    {% endfor %}
  </section>

  <section class="library-requests">
    <div>
      <h2>Ask for a story</h2>
      <p class="muted">Tell us which stock or commodity you would like explained. Requests go to your adviser for review.</p>
      <form method="post" action="{{ url_for('analysis.submit_research_request') }}" class="analysis-form">
        {{ csrf() }}
        <label>Stock or commodity<input type="text" name="asset_text" required maxlength="120" placeholder="For example, Tata Elxsi or MCX SILVER"></label>
        <label>What would you like to understand? <span class="optional">Optional</span><textarea name="note" rows="2" maxlength="1000"></textarea></label>
        <button type="submit" class="btn btn-primary">Send request</button>
      </form>
    </div>
    <div>
      <h2>{{ 'All requests' if is_admin else 'Your requests' }}</h2>
      {% if requests_list %}
      <ul class="analysis-request-list">
        {% for req in requests_list %}
        <li>
          <div><strong>{{ req.asset_text }}</strong> <span class="badge">{{ req.status|replace('_', ' ') }}</span>
            {% if req.note %}<p class="muted">{{ req.note }}</p>{% endif %}
            {% if req.admin_decision %}<p class="muted">Decision: {{ req.admin_decision }}</p>{% endif %}</div>
          {% if is_admin and req.status in ['requested', 'under_review'] %}
          <form method="post" action="{{ url_for('analysis.decide_research_request', request_id=req.request_id) }}" class="analysis-inline-actions">
            {{ csrf() }}
            <input type="hidden" name="admin_decision" value="Reviewed in portal">
            <button type="submit" name="status" value="approved" class="btn btn-primary btn-sm">Approve</button>
            <button type="submit" name="status" value="declined" class="btn btn-sm">Decline</button>
          </form>
          {% endif %}
        </li>
        {% endfor %}
      </ul>
      {% else %}
      <p class="muted">No requests yet.</p>
      {% endif %}
    </div>
  </section>
</div>
<script nonce="{{ g.csp_nonce }}">
  document.querySelectorAll("[data-progress-for]").forEach((node) => {
    let read = [];
    try { read = JSON.parse(localStorage.getItem("av_story_read:" + node.dataset.progressFor) || "[]"); } catch (_) { read = []; }
    const total = Number(node.dataset.total);
    if (read.length && total) node.textContent = read.length >= total ? "Finished" : `${read.length} of ${total} chapters read`;
  });
</script>
{% endblock %}
````

### B8d. Vocabulary page

Reader-shell `extends`, story CSS, an **Open lesson** button per term and the lesson dialog (inserted once, before the content block's closing `{% endblock %}`).

Apply from the repository root: `patch -p1 --dry-run < file.diff`, then without `--dry-run`. If a hunk fails, edit by hand using the context lines.

````diff
--- a/portal/templates/analysis/glossary.html
+++ b/portal/templates/analysis/glossary.html
@@ -1,8 +1,9 @@
-{% extends "base.html" %}
+{% extends "base.html" if is_admin else "analysis/_reader.html" %}
 {% block title %}Vocabulary Notebook{% endblock %}
 {% block breadcrumb %}Analysis{% endblock %}
 {% block extra_head %}
-<link rel="stylesheet" href="{{ url_for('static', filename='analysis.css', v=3) }}">
+<link rel="stylesheet" href="{{ url_for('static', filename='analysis.css', v=8) }}">
+<link rel="stylesheet" href="{{ url_for('static', filename='analysis-story.css', v=1) }}">
 {% endblock %}
 
 {% block content %}
@@ -24,6 +25,7 @@
           {% if p and p.saved_at %}<span class="badge">Saved</span>{% endif %}
         </div>
         <p>{{ entry.short_definition }}</p>
+        <button type="button" class="btn btn-sm term-chip" data-term-id="{{ entry.term_id }}">Open lesson</button>
         {% if entry.formula %}
           <p class="muted"><code>{{ entry.formula }}</code></p>
         {% endif %}
@@ -41,4 +43,9 @@
     {% endfor %}
   </div>
 </div>
+<dialog id="glossary-dialog" class="analysis-dialog" aria-labelledby="glossary-dialog-title">
+  <div class="analysis-dialog-head"><h3 id="glossary-dialog-title">Term</h3><button type="button" id="glossary-close-btn" class="btn btn-sm" aria-label="Close">Close</button></div>
+  <div id="glossary-dialog-body"></div>
+</dialog>
+<script src="{{ url_for('static', filename='analysis-glossary.js', v=1) }}"></script>
 {% endblock %}
````

### B8e. Fallback detail page

Loads `analysis-forecast.js` and `analysis-glossary.js` instead of the removed `analysis.js`.

Apply from the repository root: `patch -p1 --dry-run < file.diff`, then without `--dry-run`. If a hunk fails, edit by hand using the context lines.

````diff
--- a/portal/templates/analysis/detail.html
+++ b/portal/templates/analysis/detail.html
@@ -249,5 +249,6 @@
 <script nonce="{{ g.csp_nonce }}">
   window.__ANALYSIS_BUNDLE__ = {{ {'asset': bundle.asset, 'series': bundle.series, 'quotes': bundle.quotes, 'forecasts': bundle.forecasts}|tojson }};
 </script>
-<script src="{{ url_for('static', filename='analysis.js', v=7) }}"></script>
+<script src="{{ url_for('static', filename='analysis-forecast.js', v=1) }}"></script>
+<script src="{{ url_for('static', filename='analysis-glossary.js', v=1) }}"></script>
 {% endblock %}
````

### B8f. Story styles

**Target:** `portal/static/analysis-story.css`  
All colours use variables or `var(--dk-…, #light)`, so both themes work without extra rules. Includes the library, reader shell, phone chip bar, bottom-sheet dialog, print rules and the scoped `overflow-x: clip` fix for sticky navigation.

````css
/* Research story page. Light values match the existing light palette; dark values come
   from the --dk-* tokens defined in theme-dark.css. */
.story {
  --s-accent: var(--dk-accent, #542d49);
  --s-accent-soft: var(--dk-accent-soft, #f1eaef);
  --s-surface: var(--dk-surface, #ffffff);
  --s-pos: var(--positive);
  --s-neg: var(--negative);
  --s-warn: var(--amber);
  --s-pos-soft: var(--dk-pos-soft, #eaf2ed);
  --s-neg-soft: var(--dk-neg-soft, #f7ecec);
  --s-sticky-top: 0px;
  max-width: 1180px;
  margin: 0 auto;
  color: var(--ink);
}
.story p { margin: 0; }
.story-progress { position: fixed; inset: 0 0 auto; height: 3px; z-index: 70; pointer-events: none; }
.story-progress span { display: block; width: 0; height: 100%; background: var(--s-accent); }

/* Hero */
.story-hero { padding-bottom: 36px; border-bottom: 1px solid var(--line); }
.story-crumbs { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 26px; color: var(--muted); font-size: 13px; }
.story-crumbs a { color: var(--s-accent); font-weight: 600; }
.story-kicker, .story-chapter-kicker, .story-act > span, .story-toc-title, .story-toc-act, .story-idea-label {
  color: var(--muted); font-size: 11px; font-weight: 700; letter-spacing: .12em; text-transform: uppercase;
}
.story-hero h1 { margin: 10px 0 16px; font: 400 clamp(40px, 6vw, 68px)/1.02 var(--display); letter-spacing: -.03em; }
.story-hook { max-width: 34em; font: 400 clamp(19px, 2.1vw, 24px)/1.45 var(--display); }
.story-meta { margin-top: 14px !important; color: var(--muted); font-size: 13px; }
.story-stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); margin: 30px 0 0; border-top: 1px solid var(--line); }
.story-stats > div { min-width: 0; padding: 16px 16px 0 0; }
.story-stats > div + div { padding-left: 18px; border-left: 1px solid var(--line); }
.story-stats dt { color: var(--muted); font-size: 12px; }
.story-stats dd { margin: 6px 0 4px; font: 650 clamp(22px, 2.4vw, 30px)/1.1 var(--font); letter-spacing: -.02em; }
.story-stats small { display: block; color: var(--muted); font-size: 12px; }
.story-hero-figure { margin: 30px 0 0; }
.story-hero-figure figcaption, .story-source { margin-top: 10px !important; color: var(--muted); font-size: 12px; line-height: 1.5; }
.story-lwc { width: 100%; position: relative; }
.story-lwc-hero { height: 240px; }
.story-lwc-tech { height: 360px; }
.story-lwc-rsi { height: 120px; }

/* Layout and chapter rail */
.story-layout { display: grid; grid-template-columns: 210px minmax(0, 1fr); gap: 56px; margin-top: 36px; }
.story-toc { position: sticky; top: calc(var(--s-sticky-top) + 20px); align-self: start; max-height: calc(100vh - 40px); overflow: auto; }
.story-toc-title { margin-bottom: 14px !important; }
.story-toc-act { margin: 14px 0 6px !important; }
.story-toc ol { margin: 0; padding: 0; list-style: none; }
.story-toc a { display: flex; align-items: baseline; gap: 10px; padding: 7px 10px; border-left: 2px solid transparent; border-radius: 0 6px 6px 0; color: var(--muted); font-size: 13px; }
.story-toc a:hover { color: var(--ink); }
.story-toc a[aria-current="true"] { border-left-color: var(--s-accent); background: var(--s-accent-soft); color: var(--ink); font-weight: 650; }
.story-toc-num { min-width: 14px; color: var(--muted); font-variant-numeric: tabular-nums; }
.story-toc a.is-read .story-toc-num { color: var(--s-pos); }
.story-body { min-width: 0; max-width: 760px; }

/* Acts and chapters */
.story-act { padding-top: 6px; }
.story-act h2 { margin-top: 4px; font: 400 clamp(28px, 3vw, 36px)/1.15 var(--display); letter-spacing: -.02em; }
.story-chapter { padding: 30px 0 40px; border-bottom: 1px solid var(--line); scroll-margin-top: calc(var(--s-sticky-top) + 72px); }
.story-chapter h3 { margin: 6px 0 12px; font: 400 clamp(26px, 3vw, 34px)/1.2 var(--display); letter-spacing: -.02em; }
.story-answer { max-width: 40em; font-size: 18px; line-height: 1.6; }
.story-text { max-width: 42em; margin-top: 16px !important; font-size: 16px; line-height: 1.75; }
.story-key-number { display: flex; flex-wrap: wrap; align-items: baseline; gap: 6px 14px; margin: 22px 0 4px; padding: 14px 0; border-block: 1px solid var(--line); }
.story-key-number strong { color: var(--s-accent); font: 400 clamp(34px, 4vw, 48px)/1 var(--display); }
.story-key-number span { color: var(--muted); font-size: 14px; }
.story-subhead { margin: 26px 0 10px; font-size: 15px; }

/* Business flow */
.story-flow { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; margin: 24px 0 6px; padding: 0; list-style: none; }
.story-flow li { position: relative; padding: 16px; border: 1px solid var(--line); border-radius: 10px; background: var(--s-surface); }
.story-flow li:not(:last-child)::after { content: "→"; position: absolute; top: 50%; right: -13px; z-index: 1; transform: translateY(-50%); color: var(--s-accent); font-weight: 700; }
.story-flow-step { display: inline-grid; place-items: center; width: 26px; height: 26px; margin-bottom: 10px; border-radius: 50%; background: var(--s-accent-soft); color: var(--s-accent); font-size: 12px; font-weight: 700; }
.story-flow strong { display: block; font-size: 14px; line-height: 1.35; }
.story-flow p { margin-top: 6px !important; color: var(--muted); font-size: 13px; line-height: 1.5; }

/* Figures */
.story-figure { min-width: 0; margin: 24px 0 6px; }
.story-figure-title { margin-bottom: 8px !important; font-size: 13px; font-weight: 650; }
.story-figure-pair { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 28px; }
.story-figure-pair .story-figure { margin-bottom: 0; }
.story-svg { width: 100%; min-height: 200px; }
.story-svg svg { display: block; width: 100%; height: auto; overflow: visible; font-family: var(--font); }
.story-svg text { fill: var(--muted); font-size: 11px; }
.story-svg .value-label { fill: var(--ink); font-weight: 650; }
.story-svg .grid { stroke: var(--line); stroke-dasharray: 2 4; }
.story-svg .zero { stroke: var(--muted); }
.story-svg .bar { fill: var(--s-accent); opacity: .35; }
.story-svg .bar.is-last { opacity: 1; }
.story-svg .bar-profit { fill: var(--s-accent); }
.story-svg .bar-cash { fill: var(--s-pos); }
.story-svg .bar-cash.is-negative { fill: var(--s-neg); }
.story-svg .line { fill: none; stroke: var(--s-accent); stroke-width: 2.5; }
.story-svg .dot { fill: var(--s-surface); stroke: var(--s-accent); stroke-width: 2; }
.story-legend { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 14px; margin-bottom: 10px; color: var(--muted); font-size: 12px; }
.story-swatch { display: inline-block; width: 12px; height: 12px; margin-right: -8px; border-radius: 3px; vertical-align: -1px; }
.swatch-profit { background: var(--s-accent); }
.swatch-cash { background: var(--s-pos); }
.swatch-candle { background: linear-gradient(90deg, var(--s-pos) 50%, var(--s-neg) 50%); }
.swatch-sma20 { height: 3px; background: var(--s-accent); }
.swatch-sma50 { height: 3px; background: var(--s-warn); }
.swatch-volume { background: var(--line); }
.story-rsi-title { margin-top: 12px !important; }

/* Teaching blocks */
.story-idea { margin-top: 22px; padding: 14px 18px; border-left: 3px solid var(--s-accent); border-radius: 0 8px 8px 0; background: var(--s-accent-soft); }
.story-idea-label { margin-bottom: 4px !important; color: var(--s-accent); }
.story-idea p:last-child { line-height: 1.65; }
.story-terms { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 10px; margin-top: 18px; color: var(--muted); font-size: 13px; }
.story .term-chip:not(.btn) { min-height: 36px; padding: 6px 12px; border: 1px solid var(--line); border-radius: 999px; background: var(--s-surface); color: var(--s-accent); font-weight: 650; }
.story .term-chip:not(.btn):hover { border-color: var(--s-accent); }
.story-next { display: inline-flex; align-items: center; gap: 8px; margin-top: 26px; color: var(--s-accent); font-weight: 650; }

/* Valuation lesson */
.story-calc { margin-top: 22px; padding: 20px; border: 1px solid var(--line); border-radius: 12px; background: var(--s-surface); }
.story-calc-title { font-weight: 700; }
.story-calc-formula { margin: 6px 0 14px !important; color: var(--muted); font-size: 14px; }
.story-calc label { display: flex; justify-content: space-between; font-size: 14px; }
.story-calc input[type="range"] { width: 100%; margin: 10px 0; accent-color: var(--s-accent); }
.story-calc-result { font-size: 18px; font-weight: 650; }
.story-calc-note { margin-top: 8px !important; color: var(--muted); font-size: 12px; }

/* Technical readings */
.story-readings { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 28px; margin-top: 18px; }
.story-reading { padding: 14px 0; border-top: 1px solid var(--line); }
.story-reading h4 { margin: 0 0 4px; font-size: 13px; }
.story-reading p { font-size: 14px; line-height: 1.6; }
.story-caveat { margin-top: 16px; padding: 12px 14px; border: 1px dashed var(--line); border-radius: 8px; color: var(--muted); font-size: 13px; line-height: 1.6; }
.story-caveat strong { color: var(--ink); }

/* Timeline */
.story-timeline { margin: 22px 0 0; padding: 0; list-style: none; }
.story-timeline li { display: grid; grid-template-columns: 112px minmax(0, 1fr); gap: 16px; padding: 16px 0; border-top: 1px solid var(--line); }
.story-timeline time { color: var(--s-accent); font-size: 13px; font-weight: 700; }
.story-timeline p { margin-top: 4px !important; line-height: 1.6; }
.story-affects { color: var(--muted); font-size: 13px; }
.story-affects a { color: var(--s-accent); text-decoration: underline; text-underline-offset: 3px; }
.story-more { margin-top: 16px; }
.story-more summary { color: var(--s-accent); cursor: pointer; font-weight: 600; }

/* Verdict */
.story-sides { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; margin-top: 22px; }
.story-side { padding: 18px 18px 8px; border-radius: 10px; }
.story-side-up { background: var(--s-pos-soft); }
.story-side-down { background: var(--s-neg-soft); }
.story-side h4 { margin: 0; font-size: 14px; }
.story-side-up h4 { color: var(--s-pos); }
.story-side-down h4 { color: var(--s-neg); }
.story-side ul { margin: 10px 0 0; padding-left: 18px; }
.story-side li { margin-bottom: 10px; line-height: 1.55; }
.story-scenarios { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
.story-scenarios article { padding: 14px 16px; border: 1px solid var(--line); border-radius: 10px; background: var(--s-surface); }
.story-scenarios strong { display: block; margin-bottom: 6px; color: var(--s-accent); }
.story-scenarios p { color: var(--muted); font-size: 14px; line-height: 1.55; }

/* Takeaways */
.story-takeaways { margin: 22px 0 0; padding: 0; list-style: none; counter-reset: takeaway; }
.story-takeaways li { display: grid; grid-template-columns: 44px minmax(0, 1fr); align-items: baseline; padding: 12px 0; border-top: 1px solid var(--line); font-size: 17px; line-height: 1.55; counter-increment: takeaway; }
.story-takeaways li::before { content: counter(takeaway); color: var(--s-accent); font: 400 30px/1 var(--display); }
.story-lesson-card { display: grid; gap: 10px; justify-items: start; margin-top: 26px; padding: 22px; border: 1px solid var(--line); border-radius: 12px; background: var(--s-surface); }
.story-lesson-card h4 { margin: 0; font: 400 26px/1.2 var(--display); }
.story-lesson-card p { line-height: 1.6; }
.story-lesson-card .btn + .btn { margin-left: 0; }

/* Sources */
.story-sources { padding: 34px 0 10px; }
.story-sources h2 { margin-bottom: 10px; font: 400 26px/1.2 var(--display); }
.story-sources p { max-width: 46em; color: var(--muted); line-height: 1.7; }
.story-sources ol { margin-top: 14px; padding-left: 20px; }
.story-sources li { padding: 4px 0; overflow-wrap: anywhere; }
.story-sources a { color: var(--s-accent); text-decoration: underline; text-underline-offset: 3px; }

/* Glossary dialog as a bottom sheet on phones */
@media (max-width: 640px) {
  .story ~ .analysis-dialog[open] { width: 100%; max-width: none; max-height: 88vh; margin: auto 0 0; border-radius: 16px 16px 0 0; }
}

@media (max-width: 1000px) {
  .story-layout { grid-template-columns: 1fr; gap: 0; margin-top: 0; }
  .story-toc {
    position: sticky; top: var(--s-sticky-top); z-index: 30; display: flex; gap: 6px; max-height: none;
    margin: 0 -16px; padding: 10px 16px; overflow-x: auto; background: var(--bg); border-bottom: 1px solid var(--line);
    scrollbar-width: none;
  }
  .story-toc::-webkit-scrollbar { display: none; }
  .story-toc-title, .story-toc-act { display: none; }
  .story-toc ol { display: flex; gap: 6px; }
  .story-toc a { min-height: 36px; align-items: center; padding: 6px 12px; border: 1px solid var(--line); border-radius: 999px; white-space: nowrap; }
  .story-toc a[aria-current="true"] { border-color: var(--s-accent); }
  .story-body { max-width: none; }
  .story-chapter { scroll-margin-top: calc(var(--s-sticky-top) + 64px); }
}

@media (max-width: 700px) {
  .story-stats { grid-template-columns: repeat(2, minmax(0, 1fr)); row-gap: 16px; }
  .story-stats > div:nth-child(3) { padding-left: 0; border-left: 0; }
  .story-flow { grid-template-columns: 1fr; gap: 18px; }
  .story-flow li:not(:last-child)::after { content: "↓"; top: auto; right: auto; bottom: -17px; left: 26px; transform: none; }
  .story-figure-pair, .story-sides, .story-readings, .story-scenarios { grid-template-columns: 1fr; }
  .story-timeline li { grid-template-columns: 1fr; gap: 4px; }
  .story-lwc-hero { height: 190px; }
  .story-lwc-tech { height: 280px; }
  .story-answer { font-size: 17px; }
}

@media print {
  .story-toc, .story-progress, .story-next, .story-terms, .story-calc input { display: none !important; }
  .story-layout { display: block; }
  .story-chapter { break-inside: avoid-page; }
}

/* Glossary dialog content */
.analysis-dialog p { line-height: 1.6; }
.glossary-formula { padding: 10px 12px; border-radius: 8px; background: var(--dk-surface-2, #f4f1ec); font-variant-numeric: tabular-nums; }
.glossary-calc { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 10px; margin: 12px 0; padding: 12px; border: 1px solid var(--line); border-radius: 10px; }
.glossary-calc label { display: grid; gap: 4px; font-size: 12px; font-weight: 600; color: var(--muted); }
.glossary-calc input { min-height: 40px; padding: 8px 10px; border: 1px solid var(--line); border-radius: 8px; background: var(--card); color: var(--ink); font-size: 16px; }
.glossary-calc output { grid-column: 1 / -1; font-weight: 650; }
.glossary-check { margin: 14px 0 0; padding: 12px; border: 1px solid var(--line); border-radius: 10px; }
.glossary-check legend { padding: 0 4px; font-weight: 650; }
.glossary-check .btn { margin: 6px 6px 0 0; white-space: normal; text-align: left; }
.glossary-check .btn[aria-pressed="true"] { border-color: var(--dk-accent, #542d49); }
.glossary-actions { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
.glossary-feedback { min-height: 1.2em; margin-top: 8px !important; color: var(--muted); font-size: 13px; }

/* Commodity chapters */
.story-when { color: var(--s-accent); font-size: 13px; font-weight: 700; }
.story-drivers { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; margin-top: 22px; }
.story-drivers article { display: grid; gap: 6px; padding: 16px; border: 1px solid var(--line); border-radius: 10px; background: var(--s-surface); }
.story-driver-if { font-weight: 700; }
.story-drivers p:not(.story-driver-if) { color: var(--muted); font-size: 14px; line-height: 1.55; }
.story-driver-effect { justify-self: start; padding: 3px 10px; border-radius: 999px; background: var(--s-accent-soft); color: var(--s-accent); font-size: 12px; font-weight: 650; }
.story-svg .hbar { fill: var(--s-accent); opacity: .55; }
.story-svg .hbar.is-first { opacity: 1; }
@media (max-width: 700px) { .story-drivers { grid-template-columns: 1fr; } }

/* Reader shell for clients */
.reader-body { background: var(--bg); }
.reader-topbar { position: sticky; top: 0; z-index: 50; display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 12px; height: 60px; padding: 0 20px; border-bottom: 1px solid var(--line); background: var(--dk-bg, #f8f6f0); }
.reader-back { display: inline-flex; align-items: center; gap: 6px; color: var(--dk-accent, #542d49); font-weight: 650; font-size: 14px; }
.reader-brand { justify-self: center; display: inline-flex; align-items: center; gap: 8px; color: var(--ink); }
.reader-brand .brand-name { font: 400 18px/1 var(--display); }
.reader-actions { justify-self: end; display: flex; gap: 6px; }
.reader-main { max-width: 1240px; margin: 0 auto; padding: 28px 24px 40px; }
.reader-body .story { --s-sticky-top: 60px; }
.reader-footer { margin-top: 32px; color: var(--muted); font-size: 12px; text-align: center; }
@media (max-width: 640px) {
  .reader-topbar { padding: 0 12px; }
  .reader-back span { display: none; }
  .reader-main { padding: 20px 16px 32px; }
}

/* Admin market bar and empty state */
.story-admin { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; margin-top: 14px; color: var(--muted); font-size: 13px; }
.story-empty { margin-top: 24px !important; padding: 16px; border: 1px dashed var(--line); border-radius: 10px; color: var(--muted); }

/* Sticky chapter navigation needs a non-scrolling ancestor chain on story pages. */
html:has(.story), body:has(.story), .app-shell:has(.story) { overflow-x: clip; }

/* Library */
.library-hero { padding-bottom: 28px; border-bottom: 1px solid var(--line); }
.library-hero h1 { margin: 10px 0 14px; font: 400 clamp(36px, 5vw, 56px)/1.05 var(--display); letter-spacing: -.03em; }
.library-actions { margin-top: 18px; }
.library-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 320px), 1fr)); gap: 20px; margin-top: 28px; }
.story-card { position: relative; display: grid; border: 1px solid var(--line); border-radius: 14px; background: var(--s-surface); transition: border-color .16s, transform .16s; }
.story-card:hover { border-color: var(--s-accent); transform: translateY(-2px); }
.story-card-link { display: grid; gap: 10px; padding: 22px 22px 16px; color: var(--ink); }
.story-card h2 { margin: 0; font: 400 30px/1.1 var(--display); letter-spacing: -.02em; }
.story-card-hook { color: var(--muted); line-height: 1.55; }
.story-spark { width: 100%; height: 44px; margin: 4px 0; }
.story-spark polyline { fill: none; stroke: var(--s-accent); stroke-width: 2; vector-effect: non-scaling-stroke; stroke-linejoin: round; }
.story-card-stats { display: flex; flex-wrap: wrap; gap: 6px 22px; margin: 0; padding-top: 12px; border-top: 1px solid var(--line); }
.story-card-stats dt { color: var(--muted); font-size: 12px; }
.story-card-stats dd { margin: 2px 0 0; font-weight: 650; }
.story-card-cta { margin-top: 6px; color: var(--s-accent); font-weight: 650; }
.story-card-progress { margin: 0 22px 16px !important; color: var(--s-pos); font-size: 12px; font-weight: 650; }
.story-card-progress:empty { display: none; }
.story-card .badge { position: absolute; top: 14px; right: 14px; }
.library-requests { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 32px; margin-top: 40px; padding-top: 28px; border-top: 1px solid var(--line); }
.library-requests h2 { margin-bottom: 6px; font: 400 26px/1.2 var(--display); }
.library-requests .analysis-form { margin-top: 16px; }
@media (prefers-reduced-motion: reduce) { .story-card { transition: none; } .story-card:hover { transform: none; } }
@media (max-width: 760px) { .library-requests { grid-template-columns: 1fr; } }
````

### B8g. Story behaviour

**Target:** `portal/static/analysis-story.js`  
SVG charts for annual figures and gold demand, Lightweight Charts hero (baseline) and technical charts with synced RSI, chapter scrollspy and reading progress, read marks in `localStorage`, the P/E and lot calculators, and a full redraw on `themechange`.

````javascript
(function () {
  "use strict";
  const dataNode = document.getElementById("story-data");
  const root = document.querySelector(".story");
  if (!dataNode || !root) return;
  const data = JSON.parse(dataNode.textContent);
  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const NS = "http://www.w3.org/2000/svg";
  const charts = [];

  function cssVar(el, name, fallback) {
    const value = getComputedStyle(el).getPropertyValue(name).trim();
    return value || fallback;
  }
  function colors() {
    const doc = document.documentElement;
    return {
      ink: cssVar(root, "--ink", "#202529"),
      muted: cssVar(root, "--muted", "#565f62"),
      line: cssVar(root, "--line", "#dcd8cf"),
      bg: cssVar(root, "--bg", "#f8f6f0"),
      accent: cssVar(root, "--s-accent", "#542d49"),
      pos: cssVar(root, "--s-pos", "#236146"),
      neg: cssVar(root, "--s-neg", "#913e42"),
      warn: cssVar(root, "--s-warn", "#906527"),
      up: cssVar(doc, "--dk-chart-up", "#236146"),
      down: cssVar(doc, "--dk-chart-down", "#913e42"),
      grid: cssVar(doc, "--dk-chart-grid", "#ece8df"),
    };
  }
  function alpha(color, a) {
    const ctx = document.createElement("canvas").getContext("2d");
    ctx.fillStyle = color;
    const hex = ctx.fillStyle;
    if (hex.startsWith("#")) {
      const n = parseInt(hex.slice(1), 16);
      return `rgba(${n >> 16}, ${(n >> 8) & 255}, ${n & 255}, ${a})`;
    }
    return hex.replace(/rgba?\(([^)]+)\)/, (_, p) => `rgba(${p.split(",").slice(0, 3).join(",")}, ${a})`);
  }
  const fmtCr = (v) => `₹${Number(v).toLocaleString("en-IN")} cr`;
  const fmtPct = (v) => `${Number(v).toFixed(1)}%`;
  const fmtMoney = (v) => `₹${Number(v).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

  // ---------- SVG charts for reviewed annual figures ----------
  function node(tag, attrs, text) {
    const el = document.createElementNS(NS, tag);
    Object.entries(attrs || {}).forEach(([k, v]) => el.setAttribute(k, String(v)));
    if (text !== undefined) el.textContent = text;
    return el;
  }
  function shortYear(label, width) { return width < 460 ? label.replace(/^FY20/, "FY") : label; }

  function barChart(el, labels, series, opts) {
    const width = Math.max(el.clientWidth, 260), height = opts.height || 220;
    const top = 24, bottom = 30, left = 4, right = 4;
    const all = series.flatMap((s) => s.values);
    const max = Math.max(0, ...all), min = Math.min(0, ...all);
    const span = (max - min) || 1;
    const y = (v) => top + (max - v) / span * (height - top - bottom);
    const svg = node("svg", { viewBox: `0 0 ${width} ${height}`, "aria-hidden": "true" });
    const slot = (width - left - right) / labels.length;
    const group = Math.min(series.length > 1 ? 64 : 46, slot * 0.62);
    const bw = group / series.length;
    svg.append(node("line", { x1: left, x2: width - right, y1: y(0), y2: y(0), class: "zero" }));
    labels.forEach((label, i) => {
      const cx = left + slot * (i + 0.5);
      series.forEach((s, j) => {
        const v = s.values[i];
        const x = cx - group / 2 + j * bw;
        const y0 = y(Math.max(v, 0));
        const h = Math.max(Math.abs(y(v) - y(0)), 1.5);
        const cls = s.className(v, i, labels.length);
        svg.append(node("rect", { x: x + 1, y: y0, width: Math.max(bw - 2, 2), height: h, rx: 3, class: cls }));
        if (opts.labels !== false && (series.length === 1 || width > 420)) {
          const ty = v >= 0 ? y0 - 6 : y(v) + 13;
          svg.append(node("text", { x: x + bw / 2, y: ty, "text-anchor": "middle", class: "value-label" }, opts.format(v)));
        }
      });
      svg.append(node("text", { x: cx, y: height - 8, "text-anchor": "middle" }, shortYear(label, width)));
    });
    el.replaceChildren(svg);
  }

  function lineChart(el, labels, values, opts) {
    const width = Math.max(el.clientWidth, 260), height = opts.height || 220;
    const top = 26, bottom = 30, left = 18, right = 18;
    const max = Math.max(...values) * 1.15 || 1;
    const y = (v) => top + (max - v) / max * (height - top - bottom);
    const x = (i) => left + i / Math.max(1, values.length - 1) * (width - left - right);
    const svg = node("svg", { viewBox: `0 0 ${width} ${height}`, "aria-hidden": "true" });
    svg.append(node("line", { x1: 0, x2: width, y1: y(0), y2: y(0), class: "zero" }));
    svg.append(node("path", { d: values.map((v, i) => `${i ? "L" : "M"}${x(i).toFixed(1)} ${y(v).toFixed(1)}`).join(" "), class: "line" }));
    values.forEach((v, i) => {
      svg.append(node("circle", { cx: x(i), cy: y(v), r: 4.5, class: "dot" }));
      svg.append(node("text", { x: x(i), y: y(v) - 11, "text-anchor": "middle", class: "value-label" }, opts.format(v)));
      svg.append(node("text", { x: x(i), y: height - 8, "text-anchor": "middle" }, shortYear(labels[i], width)));
    });
    el.replaceChildren(svg);
  }


  function hbarChart(el, rows) {
    const width = Math.max(el.clientWidth, 260), rowH = 46, height = rows.length * rowH + 8;
    const labelW = width < 480 ? 0 : 210, valueW = 64;
    const max = Math.max(...rows.map((r) => r[1])) || 1;
    const svg = node("svg", { viewBox: `0 0 ${width} ${height}`, "aria-hidden": "true" });
    rows.forEach(([label, value], i) => {
      const y = i * rowH + 4;
      const barY = labelW ? y + 8 : y + 20;
      const barW = (width - labelW - valueW) * value / max;
      svg.append(node("text", { x: 0, y: labelW ? y + 22 : y + 12 }, label));
      svg.append(node("rect", { x: labelW, y: barY, width: Math.max(barW, 2), height: labelW ? 22 : 16, rx: 3, class: "hbar" + (i === 0 ? " is-first" : "") }));
      svg.append(node("text", { x: labelW + barW + 8, y: barY + (labelW ? 16 : 13), class: "value-label" }, `${value} t`));
    });
    el.replaceChildren(svg);
  }

  function drawFundamentals() {
    if (data.demand) document.querySelectorAll('[data-chart="demand"]').forEach((el) => hbarChart(el, data.demand.rows));
    const f = data.fundamentals;
    if (!f) return;
    document.querySelectorAll("[data-chart]").forEach((el) => {
      const kind = el.dataset.chart;
      if (kind === "sales") {
        barChart(el, f.years, [{ values: f.sales, className: (v, i, n) => "bar" + (i === n - 1 ? " is-last" : "") }], { format: fmtCr });
      } else if (kind === "profit") {
        barChart(el, f.years, [{ values: f.net_profit, className: (v, i, n) => "bar" + (i === n - 1 ? " is-last" : "") }], { format: fmtCr, height: 200 });
      } else if (kind === "margin") {
        lineChart(el, f.years, f.operating_margin_pct, { format: fmtPct, height: 200 });
      } else if (kind === "cash") {
        barChart(el, f.years, [
          { values: f.net_profit, className: () => "bar-profit" },
          { values: f.operating_cash_flow, className: (v) => "bar-cash" + (v < 0 ? " is-negative" : "") },
        ], { format: (v) => `${v < 0 ? "−" : ""}₹${Math.abs(v)}`, height: 240 });
      }
    });
  }

  // ---------- Price charts (TradingView Lightweight Charts) ----------
  const LW = window.LightweightCharts;
  const istDate = (t) => new Date((t + 19800) * 1000).toISOString().slice(0, 10);

  function baseOptions(c, interactive) {
    return {
      autoSize: true,
      layout: { background: { type: "solid", color: c.bg }, textColor: c.muted, fontFamily: getComputedStyle(document.body).fontFamily, fontSize: 11 },
      grid: { vertLines: { visible: false }, horzLines: { color: alpha(c.line, 0.6) } },
      rightPriceScale: { borderVisible: false },
      timeScale: { borderVisible: false, fixLeftEdge: true, fixRightEdge: true },
      crosshair: { mode: LW.CrosshairMode.Magnet, vertLine: { color: c.muted, labelBackgroundColor: c.accent }, horzLine: { color: c.muted, labelBackgroundColor: c.accent } },
      handleScroll: interactive, handleScale: interactive,
    };
  }

  function drawPriceCharts() {
    while (charts.length) charts.pop().remove();
    const m = data.market;
    if (!LW || !m || !m.series || !m.series.time.length) return;
    const c = colors();
    const s = m.series;

    const heroEl = document.getElementById("story-hero-chart");
    if (heroEl) {
      const hero = LW.createChart(heroEl, baseOptions(c, false));
      const line = hero.addBaselineSeries({
        baseValue: { type: "price", price: m.first.close }, lineWidth: 2, priceLineVisible: false,
        topLineColor: c.pos, topFillColor1: alpha(c.pos, 0.28), topFillColor2: alpha(c.pos, 0.03),
        bottomLineColor: c.neg, bottomFillColor1: alpha(c.neg, 0.03), bottomFillColor2: alpha(c.neg, 0.28),
      });
      line.setData(s.time.map((t, i) => ({ time: t, value: s.close[i] })));
      const markers = (data.events || []).filter((ev) => ev.date).map((ev) => {
        const idx = s.time.findIndex((t) => istDate(t) >= ev.date);
        return idx < 0 ? null : { time: s.time[idx], position: "aboveBar", color: c.accent, shape: "circle", text: ev.label };
      }).filter(Boolean).sort((a, b) => a.time - b.time);
      line.setMarkers(markers);
      hero.timeScale().fitContent();
      charts.push(hero);
    }

    const techEl = document.getElementById("story-tech-chart");
    const rsiEl = document.getElementById("story-rsi-chart");
    if (techEl) {
      const tech = LW.createChart(techEl, baseOptions(c, true));
      const candles = tech.addCandlestickSeries({
        upColor: c.up, downColor: c.down, borderUpColor: c.up, borderDownColor: c.down, wickUpColor: c.up, wickDownColor: c.down,
        priceLineVisible: false,
      });
      candles.setData(s.time.map((t, i) => ({ time: t, open: s.open[i], high: s.high[i], low: s.low[i], close: s.close[i] })));
      const volume = tech.addHistogramSeries({ priceFormat: { type: "volume" }, priceScaleId: "", lastValueVisible: false, priceLineVisible: false });
      tech.priceScale("").applyOptions({ scaleMargins: { top: 0.82, bottom: 0 } });
      volume.setData(s.time.map((t, i) => ({ time: t, value: s.volume[i] || 0, color: alpha(s.close[i] >= s.open[i] ? c.up : c.down, 0.35) })));
      const line = (values, color) => {
        if (!values.some((v) => v !== null)) return;
        const series = tech.addLineSeries({ color, lineWidth: 2, priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false });
        series.setData(s.time.map((t, i) => (values[i] === null ? { time: t } : { time: t, value: values[i] })));
      };
      line(s.sma20, c.accent);
      line(s.sma50, c.warn);
      tech.timeScale().fitContent();
      charts.push(tech);

      if (rsiEl && s.rsi14.some((v) => v !== null)) {
        const rsiChart = LW.createChart(rsiEl, { ...baseOptions(c, true), timeScale: { visible: false, fixLeftEdge: true, fixRightEdge: true } });
        const rsi = rsiChart.addLineSeries({ color: c.accent, lineWidth: 2, priceLineVisible: false });
        rsi.setData(s.time.map((t, i) => (s.rsi14[i] === null ? { time: t } : { time: t, value: s.rsi14[i] })));
        [[70, c.neg], [30, c.pos]].forEach(([price, color]) => rsi.createPriceLine({ price, color, lineWidth: 1, lineStyle: LW.LineStyle.Dashed, axisLabelVisible: true, title: "" }));
        rsiChart.priceScale("right").applyOptions({ autoScale: false, scaleMargins: { top: 0.08, bottom: 0.08 } });
        rsi.applyOptions({ autoscaleInfoProvider: () => ({ priceRange: { minValue: 0, maxValue: 100 } }) });
        let syncing = false;
        const sync = (from, to) => from.timeScale().subscribeVisibleLogicalRangeChange((range) => {
          if (!range || syncing) return;
          syncing = true; to.timeScale().setVisibleLogicalRange(range); syncing = false;
        });
        sync(tech, rsiChart); sync(rsiChart, tech);
        rsiChart.timeScale().fitContent();
        charts.push(rsiChart);
      }
    }
  }

  // ---------- Chapter rail, reading progress and "read" marks ----------
  const links = new Map([...document.querySelectorAll("[data-toc-link]")].map((a) => [a.dataset.tocLink, a]));
  const toc = document.querySelector(".story-toc");
  const readKey = `av_story_read:${root.dataset.story}`;
  let read = new Set();
  try { read = new Set(JSON.parse(localStorage.getItem(readKey) || "[]")); } catch (_) { /* storage unavailable */ }
  read.forEach((id) => links.get(id)?.classList.add("is-read"));
  function setActive(id) {
    links.forEach((a, key) => a.setAttribute("aria-current", String(key === id)));
    const a = links.get(id);
    if (a && toc && getComputedStyle(toc).display === "flex") {
      toc.scrollTo({ left: a.offsetLeft - toc.clientWidth / 2 + a.clientWidth / 2, behavior: reduceMotion ? "auto" : "smooth" });
    }
    if (a && !read.has(id)) {
      read.add(id); a.classList.add("is-read");
      try { localStorage.setItem(readKey, JSON.stringify([...read])); } catch (_) { /* ignore */ }
    }
  }
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => entries.forEach((e) => e.isIntersecting && setActive(e.target.id)),
      { rootMargin: "-30% 0px -60% 0px" });
    document.querySelectorAll("[data-chapter]").forEach((section) => io.observe(section));
  }
  const bar = document.getElementById("story-progress-bar");
  function progress() {
    if (!bar) return;
    const rect = root.getBoundingClientRect();
    const total = rect.height - innerHeight;
    bar.style.width = `${Math.min(100, Math.max(0, total > 0 ? -rect.top / total * 100 : 100))}%`;
  }
  addEventListener("scroll", progress, { passive: true });
  progress();

  // ---------- Valuation lesson ----------
  const calc = document.querySelector(".story-pe");
  if (calc) {
    const price = Number(calc.dataset.price);
    const input = calc.querySelector("#story-eps");
    const out = calc.querySelector("#story-eps-out");
    const sentence = calc.querySelector("#story-pe-sentence");
    const update = () => {
      const eps = Number(input.value);
      out.textContent = fmtMoney(eps);
      if (!(price > 0)) { sentence.textContent = "A latest price is not available yet."; return; }
      const pe = price / eps;
      sentence.textContent = `At ${fmtMoney(price)} and EPS of ${fmtMoney(eps)}, P/E would be ${pe.toFixed(1)}×. Buyers would be paying ${fmtMoney(pe)} for each ₹1 of yearly earnings per share.`;
    };
    input.addEventListener("input", update);
    update();
  }


  const lot = document.querySelector(".story-lot");
  if (lot) {
    const move = lot.querySelector("#story-move"), lots = lot.querySelector("#story-lots");
    const update = () => {
      const m = Number(move.value), n = Number(lots.value), value = m * 100 * n;
      lot.querySelector("#story-move-out").textContent = `₹${m.toLocaleString("en-IN")}`;
      lot.querySelector("#story-lots-out").textContent = String(n);
      lot.querySelector("#story-lot-sentence").textContent = `₹${m.toLocaleString("en-IN")} per 10 g × 100 × ${n} lot${n > 1 ? "s" : ""} = ₹${value.toLocaleString("en-IN")} change in contract value.`;
    };
    move.addEventListener("input", update); lots.addEventListener("input", update); update();
  }

  // ---------- Initial draw and theme/resize updates ----------
  function drawAll() { drawFundamentals(); drawPriceCharts(); }
  drawAll();
  addEventListener("themechange", drawAll);
  let resizeTimer;
  if ("ResizeObserver" in window) {
    let lastWidth = 0;
    new ResizeObserver((entries) => {
      const width = Math.round(entries[0].contentRect.width);
      if (width === lastWidth) return;
      lastWidth = width;
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(drawFundamentals, 120);
    }).observe(root);
  }
})();
````

### B8h. Shared lesson dialog

**Target:** `portal/static/analysis-glossary.js`  
Used by the story, vocabulary and fallback pages. It loads a term, renders a live calculator for terms with `calculator_kind`, runs the concept check and saves to vocabulary, all with the CSRF header.

````javascript
(function () {
  "use strict";
  const dialog = document.getElementById("glossary-dialog");
  if (!dialog) return;
  const title = document.getElementById("glossary-dialog-title");
  const body = document.getElementById("glossary-dialog-body");
  const csrf = document.querySelector('meta[name="csrf-token"]')?.content;
  const CALC_INPUTS = {
    pe: [["price", "Share price (₹)"], ["eps", "Annual EPS (₹)"]],
    pb: [["price", "Share price (₹)"], ["book_value_per_share", "Book value per share (₹)"]],
    eps: [["net_profit", "Net profit (₹)"], ["shares", "Number of shares"]],
    face_value_dividend: [["face_value", "Face value (₹)"], ["dividend_pct", "Dividend (%)"]],
    mcx_gold_lot: [["move_per_10g", "Move per 10 g (₹)"], ["lots", "Lots"]],
    operating_margin: [["operating_profit", "Operating profit (₹ cr)"], ["sales", "Sales (₹ cr)"]],
    cagr: [["start", "Starting value"], ["end", "Ending value"], ["years", "Years"]],
  };
  const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]);
  let lastFocus = null;
  async function post(url, payload) {
    const res = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf }, body: JSON.stringify(payload) });
    if (!res.ok) throw new Error(`Request failed (${res.status})`);
    return res.json();
  }
  async function openTerm(termId) {
    lastFocus = document.activeElement;
    title.textContent = "Market concept";
    body.textContent = "Loading…";
    if (!dialog.open) dialog.showModal();
    let entry;
    try {
      const res = await fetch(`/analysis/api/glossary/${encodeURIComponent(termId)}`);
      if (!res.ok) throw new Error(`Request failed (${res.status})`);
      entry = (await res.json()).entry;
    } catch (error) { body.textContent = `This lesson could not load. ${error.message}`; return; }
    title.textContent = entry.term;
    const inputs = CALC_INPUTS[entry.calculator_kind] || [];
    body.innerHTML = `
      <p>${esc(entry.short_definition)}</p>
      <p><strong>Why it matters.</strong> ${esc(entry.why_it_matters)}</p>
      ${entry.formula ? `<p class="glossary-formula">${esc(entry.formula)}</p>` : ""}
      ${inputs.length ? `<form class="glossary-calc">${inputs.map(([k, label]) => `<label>${esc(label)}<input type="number" step="any" inputmode="decimal" name="${k}" value="${esc(entry.example_inputs?.[k] ?? "")}"></label>`).join("")}<output aria-live="polite"></output></form>` : ""}
      <p><strong>Watch out.</strong> ${esc(entry.limitation)}</p>
      <fieldset class="glossary-check"><legend>${esc(entry.check_question)}</legend>
        ${entry.check_options.map((o, i) => `<button type="button" class="btn btn-sm" data-idx="${i}">${esc(o)}</button>`).join("")}
        <p class="glossary-feedback" role="status"></p></fieldset>
      <div class="glossary-actions"><button type="button" class="btn btn-primary btn-sm" data-save>Save to my vocabulary</button>
        <a class="btn btn-sm" href="${esc(entry.source_url)}" target="_blank" rel="noopener noreferrer">Read more</a></div>
      <p class="glossary-feedback" data-save-status role="status"></p>`;
    const form = body.querySelector(".glossary-calc");
    if (form) {
      let timer;
      const run = () => {
        clearTimeout(timer);
        timer = setTimeout(async () => {
          const values = Object.fromEntries([...new FormData(form)].map(([k, v]) => [k, Number(v)]));
          try {
            const out = await post("/analysis/api/learning/calculate", { kind: entry.calculator_kind, inputs: values });
            form.querySelector("output").textContent = out.ok ? out.note : out.error;
          } catch (error) { form.querySelector("output").textContent = error.message; }
        }, 250);
      };
      form.addEventListener("input", run);
      form.addEventListener("submit", (e) => e.preventDefault());
      run();
    }
    body.querySelectorAll("[data-idx]").forEach((btn) => btn.addEventListener("click", async () => {
      const feedback = body.querySelector(".glossary-check .glossary-feedback");
      try {
        const out = await post("/analysis/api/learning/check", { term_id: termId, selected_index: Number(btn.dataset.idx) });
        feedback.textContent = (out.result.correct ? "Correct. " : "Not quite. ") + out.result.explanation;
        btn.setAttribute("aria-pressed", "true");
      } catch (error) { feedback.textContent = `Your answer could not be checked. ${error.message}`; }
    }));
    body.querySelector("[data-save]").addEventListener("click", async (event) => {
      const saveBtn = event.currentTarget; // currentTarget is null after await
      const status = body.querySelector("[data-save-status]");
      try {
        await post("/analysis/api/learning/progress", { term_id: termId, saved: true });
        saveBtn.textContent = "Saved";
        status.textContent = "Saved to your vocabulary.";
      } catch (error) { status.textContent = `This term could not be saved. ${error.message}`; }
    });
  }
  document.addEventListener("click", (event) => {
    const chip = event.target.closest(".term-chip[data-term-id]");
    if (chip) openTerm(chip.dataset.termId);
  });
  document.getElementById("glossary-close-btn")?.addEventListener("click", () => dialog.close());
  dialog?.addEventListener("close", () => lastFocus?.focus?.());

})();
````

### B8i. Create `analysis-forecast.js` (`/tmp/split_analysis_js.py`)

Run `python /tmp/split_analysis_js.py .`. It keeps the forecast-chart part of `analysis.js` as `analysis-forecast.js` (used by the admin-only sample scenario model and the fallback page) and deletes `analysis.js`.

````python
"""Create analysis-forecast.js from analysis.js (forecast chart only) and delete analysis.js."""
import sys
from pathlib import Path

static = Path(sys.argv[1]) / "portal" / "static"
source = static / "analysis.js"
text = source.read_text(encoding="utf-8")
cut = text.index("  // Glossary dialog")
(static / "analysis-forecast.js").write_text(text[:cut].rstrip() + "\n})();\n", encoding="utf-8")
source.unlink()
print("analysis-forecast.js written; analysis.js removed")
````

### B9a. Tests: stories, snapshots, access, zero provider calls

**Target:** `portal/tests/test_research_stories.py`  

````python
"""Research stories: rendering, market snapshots, client access and the zero-provider-call rule."""
import re
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from werkzeug.security import generate_password_hash

from portal.backend.web import create_app

DAY = 86400
START = 1_790_000_000


def synthetic_candles(count=80):
    return {"status": "ok", "ticker": "EXAMPLE", "exchange": "NSE", "candles": [
        {"time": START + i * DAY, "open": 100 + i, "high": 102 + i, "low": 99 + i, "close": 101 + i, "volume": 1000 + i}
        for i in range(count)]}


class ResearchStoryTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.app = create_app({
            "TESTING": True, "PRODUCTION": False, "BACKEND_MODE": "local",
            "DATABASE": str(Path(directory.name) / "test.sqlite"),
            "SECRET_KEY": "story-test-only-secret", "CRON_SECRET": "story-cron-secret",
            "ADMIN_PASSWORD": "sample-admin-test-password", "ADMIN_PASSWORD_HASH": "",
        })
        self.client = self.app.test_client()

    def _token(self, path="/login"):
        return re.search(r'name="csrf-token" content="([^"]+)"', self.client.get(path).text).group(1)

    def _login_admin(self):
        self.client.post("/login", data={"csrf_token": self._token(), "login_type": "admin",
                                         "password": "sample-admin-test-password"})

    def _login_client(self):
        from portal.backend.database import get_db
        with self.app.app_context():
            get_db().execute("INSERT INTO clients(name,username,password_hash,password_changed) VALUES (?,?,?,1)",
                             ("Example client", "example", generate_password_hash("sample-client-password")))
            get_db().commit()
        self.client.post("/login", data={"csrf_token": self._token(), "login_type": "client",
                                         "identifier": "@example", "client_password": "sample-client-password"})

    def _enable_client_access(self):
        from portal.backend.database import get_db
        with self.app.app_context():
            get_db().execute("INSERT INTO settings(key,value) VALUES ('analysis_client_access','on') "
                             "ON CONFLICT(key) DO UPDATE SET value='on'")
            get_db().commit()

    def test_story_pages_render_without_provider_calls(self):
        self._login_admin()
        with patch("portal.backend.analysis_market.fetch_stock_candles") as fetch, \
                patch("portal.backend.prices.fetch_stock_candles") as fetch_prices:
            for asset, expected in (("eq_bls_polymers", "What does BLS Polymers actually do?"),
                                    ("eq_technocraft_ventures", "What does Technocraft Ventures actually do?"),
                                    ("cmd_mcx_gold", "What are you actually buying with MCX GOLD?")):
                with self.subTest(asset=asset):
                    page = self.client.get("/analysis/" + asset)
                    self.assertEqual(page.status_code, 200)
                    self.assertIn(expected, page.text)
                    self.assertIn("Sources and method", page.text)
                    self.assertIn("Educational content, not investment advice", page.text)
                    self.assertIn("Price charts appear after the next daily market update.", page.text)
                    self.assertNotIn("Fixture report:", page.text)
            fetch.assert_not_called()
            fetch_prices.assert_not_called()

    def test_admin_refresh_stores_snapshot_and_page_reads_it(self):
        self._login_admin()
        token = self._token("/analysis/eq_bls_polymers")
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles()):
            response = self.client.post("/analysis/admin/assets/eq_bls_polymers/refresh-market", data={"csrf_token": token})
        self.assertEqual(response.status_code, 302)
        with patch("portal.backend.analysis_market.fetch_stock_candles") as fetch:
            page = self.client.get("/analysis/eq_bls_polymers")
            fetch.assert_not_called()
        self.assertIn("The journey so far", page.text)
        self.assertIn('id="story-tech-chart"', page.text)

    def test_incomplete_session_is_dropped_during_market_hours(self):
        from portal.backend.analysis_market import _complete_sessions
        today_open = int(datetime(2026, 12, 8, 3, 45, tzinfo=timezone.utc).timestamp())
        rows = [{"time": today_open - DAY}, {"time": today_open}]
        during = datetime(2026, 12, 8, 6, 30, tzinfo=timezone.utc)   # 12:00 IST
        after = datetime(2026, 12, 8, 11, 0, tzinfo=timezone.utc)    # 16:30 IST
        self.assertEqual(len(_complete_sessions(rows, during)), 1)
        self.assertEqual(len(_complete_sessions(rows, after)), 2)

    def test_daily_update_refreshes_market_snapshots(self):
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles()), \
                patch("stock_analysis.providers.public_data.discover_news", return_value=[]):
            response = self.client.post("/analysis/api/daily-update", headers={"Authorization": "Bearer story-cron-secret"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(sorted(response.get_json()["market_refreshed"]),
                         ["cmd_mcx_gold", "eq_bls_polymers", "eq_technocraft_ventures"])

    def test_clients_need_the_switch_and_get_the_reader_shell(self):
        self._login_client()
        self.assertEqual(self.client.get("/analysis").status_code, 403)
        self._enable_client_access()
        library = self.client.get("/analysis")
        self.assertEqual(library.status_code, 200)
        self.assertIn("reader-topbar", library.text)
        self.assertNotIn('id="sidebar"', library.text)
        story = self.client.get("/analysis/eq_bls_polymers")
        self.assertEqual(story.status_code, 200)
        self.assertNotIn("Refresh market data", story.text)
        self.assertIn("Research stories", self.client.get("/portal").text)

    def test_clients_cannot_refresh_market_data(self):
        self._login_client()
        self._enable_client_access()
        token = self._token("/analysis")
        response = self.client.post("/analysis/admin/assets/eq_bls_polymers/refresh-market", data={"csrf_token": token})
        self.assertEqual(response.status_code, 403)


if __name__ == "__main__":
    unittest.main()
````

### B9b. Tests: theme layer, server rendering, footer, colour hygiene

**Target:** `portal/tests/test_theme.py`  
Add in Phase 2.

````python
"""Theme layer, server-rendered theme attributes, footer placement and colour hygiene."""
import re
import tempfile
import unittest
from pathlib import Path

from portal.backend.web import create_app

PORTAL = Path(__file__).resolve().parents[1]
STYLE_ATTR = re.compile(r'style="([^"]*)"', re.S)
RAW_COLOUR = re.compile(r"#[0-9a-fA-F]{3,8}\b")


def top_level_parts(selector):
    parts, depth, current = [], 0, ""
    for char in selector:
        depth += (char == "(") - (char == ")")
        if char == "," and depth == 0:
            parts.append(current.strip())
            current = ""
        else:
            current += char
    return [part for part in parts + [current.strip()] if part]


class ThemeTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.app = create_app({
            "TESTING": True, "PRODUCTION": False, "BACKEND_MODE": "local",
            "DATABASE": str(Path(directory.name) / "test.sqlite"),
            "SECRET_KEY": "theme-test-only-secret",
            "ADMIN_PASSWORD": "sample-admin-test-password", "ADMIN_PASSWORD_HASH": "",
        })
        self.client = self.app.test_client()

    def _login_admin(self):
        token = re.search(r'name="csrf-token" content="([^"]+)"', self.client.get("/login").text).group(1)
        self.client.post("/login", data={"csrf_token": token, "login_type": "admin", "password": "sample-admin-test-password"})

    def test_light_is_the_default_render(self):
        page = self.client.get("/login").text
        self.assertIn('<html lang="en">', page)
        self.assertIn('name="apple-mobile-web-app-status-bar-style" content="default"', page)
        self.assertIn('theme-dark.css', page)

    def test_dark_cookie_renders_dark_attributes(self):
        self.client.set_cookie("av_theme", "dark")
        page = self.client.get("/login").text
        self.assertIn('<html lang="en" data-theme="dark">', page)
        self.assertIn('name="apple-mobile-web-app-status-bar-style" content="black"', page)
        self.assertIn('name="theme-color" content="#211e22"', page)

    def test_brand_story_only_on_home_pages(self):
        self._login_admin()
        self.assertIn("Why Alder &amp; Vane?", self.client.get("/").text)
        for path in ("/trades", "/clients", "/payments", "/holdings", "/charts", "/settings", "/analysis"):
            with self.subTest(path=path):
                self.assertNotIn("Why Alder &amp; Vane?", self.client.get(path).text)

    def test_dark_layer_only_contains_dark_rules(self):
        css = (PORTAL / "static" / "theme-dark.css").read_text(encoding="utf-8")
        css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        css = re.sub(r"@media print\s*\{.*\}\s*$", "", css, flags=re.S)
        selectors = [s.strip() for s in re.findall(r"([^{}]+)\{", css) if s.strip() and not s.strip().startswith("@")]
        for selector in selectors:
            for part in top_level_parts(selector):
                self.assertTrue(part.startswith('[data-theme="dark"]'), part)

    def test_templates_have_no_unbridged_colours(self):
        offenders = []
        for template in sorted((PORTAL / "templates").rglob("*.html")):
            text = template.read_text(encoding="utf-8")
            for match in STYLE_ATTR.finditer(text):
                body = re.sub(r"var\(--dk-[a-z0-9-]+,\s*#[0-9a-fA-F]{3,8}\)", "", match.group(1))
                for colour in RAW_COLOUR.findall(body):
                    offenders.append(f"{template.name}: {colour}")
        self.assertEqual(offenders, [])


if __name__ == "__main__":
    unittest.main()
````

### B9c. Update existing analysis test

Replaces assertions for strings that no longer exist with the story equivalents (same intent: sources, disclaimers, no fixture text).

Apply from the repository root: `patch -p1 --dry-run < file.diff`, then without `--dry-run`. If a hunk fails, edit by hand using the context lines.

````diff
--- a/portal/tests/test_analysis.py
+++ b/portal/tests/test_analysis.py
@@ -151,13 +151,10 @@
                 response = self.client.get("/analysis/" + asset)
                 self.assertEqual(response.status_code, 200)
                 self.assertIn(expected, response.text)
-                self.assertIn("Historical fundamentals", response.text)
-                self.assertIn("Sources and limitations", response.text)
-                self.assertIn("Sample price", response.text)
-                self.assertIn("not real historical prices or validated forecasts", response.text)
-                self.assertIn("Why is it worth understanding?", response.text)
-                self.assertIn("These are sample prices, not real market data or validated predictions.", response.text)
-                self.assertIn("they do not predict the path or limit where the price could go", response.text)
+                self.assertIn("Sources and method", response.text)
+                self.assertIn("Educational content, not investment advice", response.text)
+                self.assertIn("Scenarios describe possibilities to watch, not predictions or price targets.", response.text)
+                self.assertIn("Price descriptions are calculated from end-of-day data and describe the past only.", response.text)
                 self.assertNotIn("What changed today?", response.text)
                 self.assertNotIn("Fixture report:", response.text)
````

