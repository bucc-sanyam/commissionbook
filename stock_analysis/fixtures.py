"""Labeled pilot fixtures for BLS Polymers, Technocraft Ventures, and MCX GOLD.

All figures and forecasts here are illustrative fixture data for development
and offline testing when live provider credentials are unavailable.
"""
from __future__ import annotations

from stock_analysis.contracts import Asset, Series, Quote, Evidence, Forecast, Report


PILOT_ASSETS: dict[str, Asset] = {
    "eq_bls_polymers": Asset(
        asset_id="eq_bls_polymers",
        name="BLS Polymers",
        asset_type="equity",
        exchange="NSE",
        isin="INE000A01018",  # Placeholder verified-format ISIN for fixture
        provider_mappings={"nse": "BLSPOLY", "bse": "543210", "yfinance": "BLSPOLY.NS"},
        currency="INR",
        units="₹ / share",
        research_enabled=True,
        is_fixture=True,
    ),
    "eq_technocraft_ventures": Asset(
        asset_id="eq_technocraft_ventures",
        name="Technocraft Ventures",
        asset_type="equity",
        exchange="NSE",
        isin="INE000B01026",  # Distinct canonical ISIN for fixture
        provider_mappings={"nse": "TECHVENT", "bse": "543211", "yfinance": "TECHVENT.NS"},
        currency="INR",
        units="₹ / share",
        research_enabled=True,
        is_fixture=True,
    ),
    "cmd_mcx_gold": Asset(
        asset_id="cmd_mcx_gold",
        name="MCX GOLD",
        asset_type="commodity",
        exchange="MCX",
        isin=None,
        provider_mappings={"mcx": "FUTCOM:GOLD", "mcx_rolling": "MCX:GOLD_ROLLING"},
        currency="INR",
        units="₹ / 10 g",
        research_enabled=True,
        is_fixture=True,
    ),
}


PILOT_SERIES: dict[str, list[Series]] = {
    "eq_bls_polymers": [
        Series(
            series_id="ser_bls_polymers_adj",
            asset_id="eq_bls_polymers",
            series_kind="adjusted_equity",
            currency="INR",
            units="₹ / share",
            adjustment_basis="split_and_dividend_adjusted",
            provider_instrument_id="BLSPOLY.NS",
        )
    ],
    "eq_technocraft_ventures": [
        Series(
            series_id="ser_technocraft_adj",
            asset_id="eq_technocraft_ventures",
            series_kind="adjusted_equity",
            currency="INR",
            units="₹ / share",
            adjustment_basis="split_and_dividend_adjusted",
            provider_instrument_id="TECHVENT.NS",
        )
    ],
    "cmd_mcx_gold": [
        Series(
            series_id="ser_mcx_gold_active",
            asset_id="cmd_mcx_gold",
            series_kind="active_contract",
            currency="INR",
            units="₹ / 10 g",
            expiry="2027-02-05",
            lot_size="1 kg",
            provider_instrument_id="FUTCOM/GOLD/05FEB2027",
        ),
        Series(
            series_id="ser_mcx_gold_rolling",
            asset_id="cmd_mcx_gold",
            series_kind="rolling_reference",
            currency="INR",
            units="₹ / 10 g",
            lot_size="1 kg",
            roll_policy_version="mcx-gold-roll-v1",
            adjustment_basis="unadjusted_front_to_next_5d_pre_expiry",
            provider_instrument_id="MCX:GOLD_ROLLING",
        ),
    ],
}


def _build_observed_quotes(series_id: str, units: str, base_price: float, deltas: list[float]) -> list[Quote]:
    dates = [
        "2026-11-24", "2026-11-25", "2026-11-26", "2026-11-27", "2026-11-28",
        "2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04", "2026-12-05",
        "2026-12-08",
    ]
    quotes: list[Quote] = []
    price = base_price
    for d, delta in zip(dates, deltas):
        price = round(price + delta, 2)
        quotes.append(
            Quote(
                series_id=series_id,
                timestamp=f"{d}T15:30:00+05:30",
                currency="INR",
                units=units,
                provider="fixture",
                retrieved_at="2026-12-08T08:30:00+05:30",
                open=round(price - 1.5, 2),
                high=round(price + 2.5, 2),
                low=round(price - 2.0, 2),
                close=price,
                volume=125000.0,
                completeness="complete",
                delay_status="fixture",
            )
        )
    return quotes


PILOT_QUOTES: dict[str, list[Quote]] = {
    "ser_bls_polymers_adj": _build_observed_quotes(
        "ser_bls_polymers_adj", "₹ / share", 240.0, [1.5, -0.8, 2.1, 0.9, -1.2, 1.8, 0.5, -0.4, 1.1, 0.7, 1.2]
    ),
    "ser_technocraft_adj": _build_observed_quotes(
        "ser_technocraft_adj", "₹ / share", 412.0, [-2.0, 3.1, 1.4, -0.5, 2.2, -1.1, 1.9, 2.4, -0.8, 1.5, 2.0]
    ),
    "ser_mcx_gold_active": _build_observed_quotes(
        "ser_mcx_gold_active", "₹ / 10 g", 76400.0, [120, -80, 210, 150, -95, 180, 90, -60, 140, 110, 135]
    ),
    "ser_mcx_gold_rolling": _build_observed_quotes(
        "ser_mcx_gold_rolling", "₹ / 10 g", 76400.0, [120, -80, 210, 150, -95, 180, 90, -60, 140, 110, 135]
    ),
}


def _make_forecasts(asset_id: str, series_id: str, anchor: float, units: str, report_id: str, is_gold: bool = False) -> list[Forecast]:
    horizons = [
        ("1w", "2026-12-15", 0.97, 1.01, 1.04, None),
        ("1m", "2027-01-08", 0.93, 1.03, 1.09, None),
        ("3m", "2027-03-08", 0.88, 1.06, 1.16, "Rolling reference series validation pending" if is_gold else None),
        ("6m", "2027-06-08", 0.82, 1.10, 1.24, "Rolling reference series validation pending" if is_gold else None),
        ("1y", "2027-12-08", 0.75, 1.16, 1.38, "Rolling reference series validation pending" if is_gold else None),
    ]
    out: list[Forecast] = []
    for h, target_date, d_mul, c_mul, u_mul, unavail in horizons:
        out.append(
            Forecast(
                forecast_id=f"fc_{asset_id}_{h}_v1",
                series_id=series_id,
                asset_id=asset_id,
                issue_time="2026-12-08T08:30:00+05:30",
                target_date=target_date,
                horizon=h,  # type: ignore[arg-type]
                anchor_price=anchor,
                downside=None if unavail else round(anchor * d_mul, 2),
                central=None if unavail else round(anchor * c_mul, 2),
                upside=None if unavail else round(anchor * u_mul, 2),
                units=units,
                model_version="fixture-baseline-v1",
                evaluation_status="unvalidated_fixture",
                source_report_id=report_id,
                path_type="terminal_only",
                range_label="Scenario range",
                unavailable_reason=unavail,
            )
        )
    return out


PILOT_FORECASTS: dict[str, list[Forecast]] = {
    "eq_bls_polymers": _make_forecasts("eq_bls_polymers", "ser_bls_polymers_adj", 247.4, "₹ / share", "rep_bls_v1"),
    "eq_technocraft_ventures": _make_forecasts("eq_technocraft_ventures", "ser_technocraft_adj", 422.1, "₹ / share", "rep_tech_v1"),
    "cmd_mcx_gold": _make_forecasts("cmd_mcx_gold", "ser_mcx_gold_rolling", 77290.0, "₹ / 10 g", "rep_gold_v1", is_gold=True),
}


PILOT_EVIDENCE: dict[str, list[Evidence]] = {
    "eq_bls_polymers": [
        Evidence(
            evidence_id="ev_bls_1",
            asset_id="eq_bls_polymers",
            canonical_url="https://www.nseindia.com/",
            publisher="NSE Filings (Fixture)",
            published_at="2026-11-14T18:00:00+05:30",
            retrieved_at="2026-12-08T08:00:00+05:30",
            title="Q2 FY27 quarterly results and margin commentary",
            summary="Polymer compounding volumes grew steadily while raw material costs stabilized.",
            reporting_period="Q2 FY27",
            stance="supporting",
        ),
        Evidence(
            evidence_id="ev_bls_2",
            asset_id="eq_bls_polymers",
            canonical_url="https://www.bseindia.com/",
            publisher="Sector Note (Fixture)",
            published_at="2026-12-01T10:00:00+05:30",
            retrieved_at="2026-12-08T08:00:00+05:30",
            title="Crude-linked polymer feedstock volatility",
            summary="Feedstock price swings remain a key gross-margin sensitivity.",
            stance="conflicting",
        ),
    ],
    "eq_technocraft_ventures": [
        Evidence(
            evidence_id="ev_tech_1",
            asset_id="eq_technocraft_ventures",
            canonical_url="https://www.nseindia.com/",
            publisher="NSE Filings (Fixture)",
            published_at="2026-11-18T17:30:00+05:30",
            retrieved_at="2026-12-08T08:00:00+05:30",
            title="Order book execution and working capital update",
            summary="Contracted engineering orders provide revenue visibility; receivables collection remains in focus.",
            reporting_period="Q2 FY27",
            stance="supporting",
        ),
    ],
    "cmd_mcx_gold": [
        Evidence(
            evidence_id="ev_gold_1",
            asset_id="cmd_mcx_gold",
            canonical_url="https://www.mcxindia.com/en/products/bullion/gold",
            publisher="MCX Contract Specifications (Fixture)",
            published_at="2026-12-08T08:00:00+05:30",
            retrieved_at="2026-12-08T08:00:00+05:30",
            title="MCX GOLD 1 kg contract quoted per 10 grams",
            summary="Standard MCX GOLD is quoted in ₹ / 10 g with a 1 kg trading unit.",
            stance="supporting",
        ),
    ],
}


PILOT_REPORTS: dict[str, Report] = {
    "eq_bls_polymers": Report(
        report_id="rep_bls_v1",
        asset_id="eq_bls_polymers",
        version=1,
        cutoff="2026-12-08T08:30:00+05:30",
        summary="Fixture report: BLS Polymers shows steady compounding demand; margins depend on polymer feedstock costs.",
        sections={
            "strongest_evidence": "Consistent volume growth in specialty polymer compounds (fixture).",
            "primary_risk": "Input cost spikes from crude-derived resin prices.",
            "change_triggers": "Quarterly gross margin compression below 18% or delayed capacity ramp.",
            "what_changed_today": "No material change; fixture baseline initialized.",
            "fundamentals": {"P/E": "24.2x (TTM)", "P/B": "3.8x", "EPS": "₹10.22", "Face value": "₹10"},
            "technicals": {"Trend": "Constructive above 20-day average", "RSI (14)": "58.4", "Limitation": "Fixture series"},
            "news_sentiment": "Neutral to mildly positive; awaiting live news feed.",
        },
        cited_evidence_ids=["ev_bls_1", "ev_bls_2"],
        quality_checks={"units_verified": True, "evidence_linked": True, "is_fixture": True},
        publication_state="published",
        published_at="2026-12-08T08:30:00+05:30",
        change_summary="Initial fixture publication.",
        is_fixture=True,
    ),
    "eq_technocraft_ventures": Report(
        report_id="rep_tech_v1",
        asset_id="eq_technocraft_ventures",
        version=1,
        cutoff="2026-12-08T08:30:00+05:30",
        summary="Fixture report: Technocraft Ventures is supported by contracted order-book visibility, balanced by working-capital timing.",
        sections={
            "strongest_evidence": "Healthy order book across engineering and industrial segments (fixture).",
            "primary_risk": "Execution delays or slower customer collections.",
            "change_triggers": "Order-book cancellations or rising receivable days.",
            "what_changed_today": "No material change; fixture baseline initialized.",
            "fundamentals": {"P/E": "19.5x (TTM)", "P/B": "2.9x", "EPS": "₹21.65", "Order book": "₹1,450 Cr"},
            "technicals": {"Trend": "Consolidating near highs", "RSI (14)": "54.1", "Limitation": "Fixture series"},
            "news_sentiment": "Neutral; awaiting live news feed.",
        },
        cited_evidence_ids=["ev_tech_1"],
        quality_checks={"units_verified": True, "evidence_linked": True, "is_fixture": True},
        publication_state="published",
        published_at="2026-12-08T08:30:00+05:30",
        change_summary="Initial fixture publication.",
        is_fixture=True,
    ),
    "cmd_mcx_gold": Report(
        report_id="rep_gold_v1",
        asset_id="cmd_mcx_gold",
        version=1,
        cutoff="2026-12-08T08:30:00+05:30",
        summary="Fixture report: MCX GOLD is quoted in ₹ / 10 g (1 kg lot). Near-term outlook tracks USD/INR and global real yields.",
        sections={
            "strongest_evidence": "MCX contract specifications verified; domestic demand and currency movements drive ₹ / 10 g pricing.",
            "primary_risk": "Sharp USD/INR appreciation or rising real interest rates.",
            "change_triggers": "Central bank rate guidance shifts or import duty changes.",
            "what_changed_today": "No material change; fixture baseline initialized.",
            "commodity_drivers": {"Quote unit": "₹ / 10 g", "Lot size": "1 kg (100 × 10 g)", "Key drivers": "USD/INR, US real yields, festive demand"},
            "technicals": {"Trend": "Gradual uptrend", "RSI (14)": "61.0", "Limitation": "Long-horizon rolling series pending validation"},
            "news_sentiment": "Balanced; awaiting live MCX & macro feed.",
        },
        cited_evidence_ids=["ev_gold_1"],
        quality_checks={"units_verified": True, "evidence_linked": True, "is_fixture": True},
        publication_state="published",
        published_at="2026-12-08T08:30:00+05:30",
        change_summary="Initial fixture publication.",
        is_fixture=True,
    ),
}
