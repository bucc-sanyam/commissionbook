"""Versioned glossary definitions, calculators, and concept checks."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from stock_analysis.config import DEFAULT_CONFIG
from stock_analysis.contracts import GlossaryEntry, LearningProgress


GLOSSARY_ENTRIES: dict[str, GlossaryEntry] = {
    "pe": GlossaryEntry(
        term_id="pe",
        version=1,
        term="P/E (Price-to-Earnings)",
        short_definition="The share price divided by annual earnings per share (EPS). It shows how many rupees investors pay for ₹1 of annual profit.",
        why_it_matters="Helps compare whether an equity like BLS Polymers or Technocraft Ventures is priced richly or modestly relative to its earnings.",
        formula="P/E = Share Price (₹) / Annual EPS (₹)",
        example_inputs={"price": 247.4, "eps": 10.22, "period": "TTM", "basis": "consolidated"},
        limitation="Not meaningful when earnings are negative or distorted by one-time exceptional gains or losses.",
        check_question="If a stock trades at ₹240 and its trailing 12-month EPS is ₹12, what is its P/E?",
        check_options=["10x", "20x", "28.8x"],
        check_answer_index=1,
        check_explanation="P/E = 240 / 12 = 20x. Always check whether EPS is trailing (TTM) or forward, and whether exceptional items are excluded.",
        source_url="https://zerodha.com/varsity/chapter/the-p-e-ratio/",
        reviewed_at="2026-12-08",
        applicability=["equity"],
        calculator_kind="pe",
    ),
    "pb": GlossaryEntry(
        term_id="pb",
        version=1,
        term="P/B (Price-to-Book)",
        short_definition="The share price divided by recorded net assets (book value) per share.",
        why_it_matters="Useful for asset-heavy manufacturing and industrial businesses where plant and working capital matter.",
        formula="P/B = Share Price (₹) / Book Value per Share (₹)",
        example_inputs={"price": 247.4, "book_value_per_share": 65.1},
        limitation="Book value reflects historical accounting cost, not market replacement value, and is unhelpful if net worth is negative.",
        check_question="When is P/B most misleading?",
        check_options=[
            "When comparing two banks with similar accounting",
            "When a company has negative book value or mostly intangible brand value",
            "When the share price is above ₹100",
        ],
        check_answer_index=1,
        check_explanation="Negative or heavily intangible-driven book value distorts P/B.",
        source_url="https://zerodha.com/varsity/",
        reviewed_at="2026-12-08",
        applicability=["equity"],
        calculator_kind="pb",
    ),
    "face_value": GlossaryEntry(
        term_id="face_value",
        version=1,
        term="Face Value",
        short_definition="The nominal value assigned to each share in the company's share-capital records (commonly ₹1, ₹2, ₹5, or ₹10 in India).",
        why_it_matters="Stock splits divide the face value, and Indian companies often announce dividends as a percentage of face value rather than market price.",
        formula="Dividend per Share (₹) = Face Value (₹) × Dividend %",
        example_inputs={"face_value": 10.0, "dividend_pct": 50.0},
        limitation="Face value does not measure a company's market worth; a ₹10 face-value stock is not inherently cheaper than a ₹2 face-value stock.",
        check_question="If face value is ₹10 and a company declares a 50% dividend, what is the dividend per share?",
        check_options=["₹5", "₹50", "₹0.50"],
        check_answer_index=0,
        check_explanation="50% of ₹10 face value equals ₹5 per share, regardless of the current market price.",
        source_url="https://zerodha.com/varsity/",
        reviewed_at="2026-12-08",
        applicability=["equity"],
        calculator_kind="face_value_dividend",
    ),
    "eps": GlossaryEntry(
        term_id="eps",
        version=1,
        term="EPS (Earnings Per Share)",
        short_definition="Net profit attributed to each ordinary share over a reporting period.",
        why_it_matters="Shows per-share profitability and is the denominator for P/E. Diluted EPS accounts for potential new shares.",
        formula="EPS = Net Profit (₹) / Weighted Average Shares",
        example_inputs={"net_profit_cr": 102.2, "shares_cr": 10.0, "basis": "diluted"},
        limitation="Can be boosted by share buybacks or one-time gains without underlying operating growth.",
        check_question="Why do analysts prefer diluted EPS over basic EPS?",
        check_options=[
            "It includes potential shares from options or convertibles",
            "It ignores taxes",
            "It always produces a higher number",
        ],
        check_answer_index=0,
        check_explanation="Diluted EPS reflects the conservative per-share profit if convertible securities become shares.",
        source_url="https://zerodha.com/varsity/",
        reviewed_at="2026-12-08",
        applicability=["equity"],
        calculator_kind="eps",
    ),
    "cash_flow": GlossaryEntry(
        term_id="cash_flow",
        version=1,
        term="Operating Cash Flow",
        short_definition="Actual cash generated by core business operations after collecting from customers and paying suppliers.",
        why_it_matters="A company can report accounting profit while running low on cash if customer receivables pile up.",
        formula="Cash Flow Conversion = Operating Cash Flow / Net Profit",
        example_inputs={"operating_cash_flow": 95.0, "net_profit": 102.2},
        limitation="Single-quarter cash flow can be lumpy due to inventory or tax payment timing.",
        check_question="If net profit rises sharply but operating cash flow is negative, what should you check?",
        check_options=[
            "Whether customer receivables or inventory jumped",
            "Whether the face value changed",
            "Nothing, accounting profit is always cash",
        ],
        check_answer_index=0,
        check_explanation="Rising receivables or inventory tie up cash even when accounting revenue is booked.",
        source_url="https://zerodha.com/varsity/",
        reviewed_at="2026-12-08",
        applicability=["equity"],
        calculator_kind=None,
    ),
    "order_book": GlossaryEntry(
        term_id="order_book",
        version=1,
        term="Order Book",
        short_definition="The total value of contracted customer orders awaiting execution and delivery.",
        why_it_matters="For engineering and industrial firms like Technocraft Ventures, order-book size indicates future revenue visibility.",
        formula="Book-to-Bill = New Orders / Revenue in Period",
        example_inputs={"order_book_cr": 1450.0, "annual_revenue_cr": 980.0},
        limitation="Orders only become profit if executed on time, within cost budgets, and collected from customers.",
        check_question="Does a large order book guarantee higher profit?",
        check_options=[
            "Yes, orders always convert at fixed margins",
            "No, execution delays or cost inflation can squeeze margins",
        ],
        check_answer_index=1,
        check_explanation="Execution, input costs, and payment collection determine whether orders turn into cash profit.",
        source_url="https://zerodha.com/varsity/",
        reviewed_at="2026-12-08",
        applicability=["equity"],
        calculator_kind=None,
    ),
    "rsi": GlossaryEntry(
        term_id="rsi",
        version=1,
        term="RSI (Relative Strength Index)",
        short_definition="A momentum indicator (0 to 100) comparing recent average price gains to recent average losses over a lookback period (typically 14 sessions).",
        why_it_matters="Helps gauge whether recent price movement has been unusually strong or stretched.",
        formula="RSI = 100 - (100 / (1 + Avg Gain / Avg Loss))",
        example_inputs={"lookback_days": 14, "current_rsi": 58.4},
        limitation="In a strong trend, RSI can stay above 70 or below 30 for weeks without an immediate reversal.",
        check_question="What does an RSI of 75 alone tell you?",
        check_options=[
            "Recent gains have been strong relative to losses, not a guaranteed reversal",
            "The company's earnings doubled",
        ],
        check_answer_index=0,
        check_explanation="RSI measures recent price momentum, not fundamental value or guaranteed turning points.",
        source_url="https://zerodha.com/varsity/",
        reviewed_at="2026-12-08",
        applicability=["equity", "commodity"],
        calculator_kind=None,
    ),
    "quote_unit_vs_lot_size": GlossaryEntry(
        term_id="quote_unit_vs_lot_size",
        version=1,
        term="Quote Unit vs Lot Size (MCX GOLD)",
        short_definition="MCX GOLD is quoted in rupees per 10 grams, while one standard contract lot represents 1 kilogram (100 × 10 g).",
        why_it_matters="A ₹100 move in the quoted ₹ / 10 g price changes a 1 kg contract's value by ₹10,000 before costs.",
        formula="Contract Exposure (₹) = Quote (₹ / 10 g) × 100",
        example_inputs={"quote_per_10g": 77290.0, "move_per_10g": 100.0, "lot_multiplier": 100},
        limitation="Lot size, margin deposit, and total contract exposure are distinct quantities; margin is only a fraction of exposure.",
        check_question="If MCX GOLD rises by ₹100 per 10 g, what is the value change on one 1 kg lot?",
        check_options=["₹100", "₹1,000", "₹10,000"],
        check_answer_index=2,
        check_explanation="1 kg = 1,000 g = 100 units of 10 g. So ₹100 × 100 = ₹10,000.",
        source_url="https://www.mcxindia.com/en/products/bullion/gold",
        reviewed_at="2026-12-08",
        applicability=["commodity"],
        calculator_kind="mcx_gold_lot",
    ),
    "expiry": GlossaryEntry(
        term_id="expiry",
        version=1,
        term="Contract Expiry",
        short_definition="The final date on which a specific futures contract settles or expires.",
        why_it_matters="A single MCX GOLD contract cannot be used directly for horizons beyond its expiry date.",
        formula=None,
        example_inputs={"contract": "FUTCOM/GOLD/05FEB2027", "expiry": "2027-02-05"},
        limitation="Liquidity often shifts to the next contract several days before the formal expiry date.",
        check_question="Why does a 1-year forecast need a rolling MCX GOLD reference series?",
        check_options=[
            "Because a single near-month contract expires before 1 year",
            "Because gold has no expiry",
        ],
        check_answer_index=0,
        check_explanation="A single futures contract only exists until its expiry date.",
        source_url="https://www.mcxindia.com/en/products/bullion/gold",
        reviewed_at="2026-12-08",
        applicability=["commodity"],
        calculator_kind=None,
    ),
    "rollover": GlossaryEntry(
        term_id="rollover",
        version=1,
        term="Futures Rollover",
        short_definition="Shifting a reference series or position from an expiring near-month contract to the next active contract.",
        why_it_matters="Roll dates and price gaps between contracts must be documented so long-horizon evaluations stay accurate.",
        formula=None,
        example_inputs={"roll_rule": "5 trading days before expiry"},
        limitation="The next contract may trade at a different price (contango or backwardation) due to carry costs.",
        check_question="Why must roll dates be marked on a rolling reference chart?",
        check_options=[
            "So price steps between contracts are not mistaken for spot returns",
            "To hide missing data",
        ],
        check_answer_index=0,
        check_explanation="Marking roll dates separates contract-switch price differences from actual market moves.",
        source_url="https://www.cmegroup.com/education/lessons/product-gold",
        reviewed_at="2026-12-08",
        applicability=["commodity"],
        calculator_kind=None,
    ),
}


def list_glossary_entries(asset_type: Optional[str] = None) -> list[GlossaryEntry]:
    entries = list(GLOSSARY_ENTRIES.values())
    if asset_type:
        entries = [e for e in entries if asset_type in e.applicability]
    return entries


def get_glossary_entry(term_id: str) -> Optional[GlossaryEntry]:
    return GLOSSARY_ENTRIES.get(term_id)


def evaluate_calculator(kind: str, inputs: dict[str, Any]) -> dict[str, Any]:
    """Deterministic educational calculators for market terms."""
    if kind == "pe":
        price = float(inputs.get("price", 0))
        eps = float(inputs.get("eps", 0))
        if eps <= 0:
            return {"ok": False, "error": "P/E is not meaningful when EPS is zero or negative."}
        return {"ok": True, "result": round(price / eps, 2), "unit": "x", "note": f"₹{price:,.2f} / ₹{eps:,.2f} = {price / eps:.2f}x"}
    if kind == "pb":
        price = float(inputs.get("price", 0))
        bv = float(inputs.get("book_value_per_share", 0))
        if bv <= 0:
            return {"ok": False, "error": "P/B is not meaningful when book value per share is zero or negative."}
        return {"ok": True, "result": round(price / bv, 2), "unit": "x", "note": f"₹{price:,.2f} / ₹{bv:,.2f} = {price / bv:.2f}x"}
    if kind == "eps":
        profit = float(inputs.get("net_profit", 0))
        shares = float(inputs.get("shares", 0))
        if shares <= 0:
            return {"ok": False, "error": "Share count must be positive."}
        return {"ok": True, "result": round(profit / shares, 2), "unit": "₹ / share", "note": f"₹{profit:,.2f} / {shares:,.2f} = ₹{profit / shares:.2f}"}
    if kind == "face_value_dividend":
        fv = float(inputs.get("face_value", 10))
        pct = float(inputs.get("dividend_pct", 0))
        dps = fv * (pct / 100.0)
        return {"ok": True, "result": round(dps, 2), "unit": "₹ / share", "note": f"{pct:.1f}% of ₹{fv:.2f} face value = ₹{dps:.2f} per share"}
    if kind == "mcx_gold_lot":
        move_per_10g = float(inputs.get("move_per_10g", 100))
        lots = float(inputs.get("lots", 1))
        impact = move_per_10g * 100.0 * lots
        return {
            "ok": True,
            "result": round(impact, 2),
            "unit": "₹",
            "note": f"₹{move_per_10g:,.2f} per 10 g × 100 × {lots:g} lot(s) = ₹{impact:,.2f} before costs",
        }
    return {"ok": False, "error": f"Unknown calculator kind: {kind}"}


def evaluate_concept_check(
    term_id: str,
    selected_index: int,
    prior_stage: int = 0,
    now: Optional[datetime] = None,
) -> dict[str, Any]:
    entry = GLOSSARY_ENTRIES.get(term_id)
    if not entry:
        raise KeyError(f"Unknown term_id: {term_id}")
    now_dt = now or datetime.now(timezone.utc)
    correct = int(selected_index) == entry.check_answer_index
    intervals = DEFAULT_CONFIG.review_intervals_days
    if correct:
        stage = min(prior_stage + 1, len(intervals))
        days = intervals[stage - 1]
    else:
        stage = 0
        days = 0  # Earlier review opportunity
    next_review = (now_dt + timedelta(days=days)).isoformat()
    return {
        "term_id": term_id,
        "correct": correct,
        "explanation": entry.check_explanation,
        "review_stage": stage,
        "next_review_at": next_review,
        "next_review_days": days,
    }


def pick_daily_concept(
    asset_type: str,
    progress_by_term: dict[str, LearningProgress],
) -> Optional[GlossaryEntry]:
    """Offer one relevant daily concept based on asset type and saved/due terms."""
    candidates = list_glossary_entries(asset_type=asset_type)
    if not candidates:
        return None
    # Prefer terms not yet answered correctly
    for entry in candidates:
        prog = progress_by_term.get(entry.term_id)
        if prog is None or not prog.answered_correctly:
            return entry
    return candidates[0]
