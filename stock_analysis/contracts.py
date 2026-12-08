"""Typed data contracts and validation shared at the stock_analysis boundary."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime, date, timezone
from typing import Any, Literal, Optional


AssetType = Literal["equity", "commodity"]
SeriesKind = Literal["adjusted_equity", "active_contract", "rolling_reference"]
DelayStatus = Literal["real_time", "delayed", "end_of_day", "fixture"]
RequestStatus = Literal["requested", "under_review", "approved", "declined", "fulfilled"]
RunKind = Literal["initial", "update"]
RunState = Literal["queued", "running", "waiting_for_retry", "draft_ready", "failed", "complete"]
PublicationState = Literal["draft", "published", "archived"]
Horizon = Literal["1w", "1m", "3m", "6m", "1y"]
PathType = Literal["terminal_only", "daily_path"]


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class Asset:
    asset_id: str
    name: str
    asset_type: AssetType
    exchange: str
    currency: str
    units: str
    isin: Optional[str] = None
    provider_mappings: dict[str, str] = field(default_factory=dict)
    research_enabled: bool = False
    is_fixture: bool = False

    def validate(self) -> None:
        if not self.asset_id or not self.name:
            raise ValueError("asset_id and name are required")
        if self.asset_type == "equity" and not self.isin:
            raise ValueError(f"Equity {self.asset_id} requires an ISIN")
        if self.asset_id == "cmd_mcx_gold" and self.units != "₹ / 10 g":
            raise ValueError("MCX GOLD units must be '₹ / 10 g'")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Series:
    series_id: str
    asset_id: str
    series_kind: SeriesKind
    currency: str
    units: str
    expiry: Optional[str] = None
    lot_size: Optional[str] = None
    roll_policy_version: Optional[str] = None
    adjustment_basis: Optional[str] = None
    provider_instrument_id: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Quote:
    series_id: str
    timestamp: str
    currency: str
    units: str
    provider: str
    retrieved_at: str
    close: float
    open: Optional[float] = None
    high: Optional[float] = None
    low: Optional[float] = None
    volume: Optional[float] = None
    completeness: str = "complete"
    delay_status: DelayStatus = "end_of_day"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Evidence:
    evidence_id: str
    asset_id: str
    canonical_url: str
    publisher: str
    published_at: str
    retrieved_at: str
    title: str
    summary: str
    reporting_period: Optional[str] = None
    content_hash: Optional[str] = None
    revision: int = 1
    coverage_status: str = "verified"
    stance: Literal["supporting", "conflicting", "neutral"] = "neutral"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ResearchRequest:
    request_id: str
    client_id: str
    asset_text: str
    status: RequestStatus = "requested"
    asset_id: Optional[str] = None
    note: str = ""
    admin_decision: Optional[str] = None
    created_at: str = field(default_factory=utc_now_iso)
    updated_at: str = field(default_factory=utc_now_iso)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ResearchRun:
    run_id: str
    asset_id: str
    kind: RunKind
    cutoff: str
    idempotency_key: str
    state: RunState = "queued"
    lease_owner: Optional[str] = None
    lease_expires_at: Optional[str] = None
    checkpoint: dict[str, Any] = field(default_factory=dict)
    attempts: int = 0
    model_version: str = "baseline-v1"
    config_version: str = "v1"
    cost_usd: float = 0.0
    error: Optional[str] = None
    created_at: str = field(default_factory=utc_now_iso)
    updated_at: str = field(default_factory=utc_now_iso)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Forecast:
    forecast_id: str
    series_id: str
    asset_id: str
    issue_time: str
    target_date: str
    horizon: Horizon
    anchor_price: float
    downside: Optional[float]
    central: Optional[float]
    upside: Optional[float]
    units: str
    model_version: str
    evaluation_status: str
    source_report_id: str
    path_type: PathType = "terminal_only"
    range_label: str = "Scenario range"
    unavailable_reason: Optional[str] = None
    daily_path: list[dict[str, Any]] = field(default_factory=list)

    def validate(self) -> None:
        if self.unavailable_reason is None:
            if self.downside is None or self.central is None or self.upside is None:
                raise ValueError("Available forecast must have downside, central, and upside")
            if not (self.downside <= self.central <= self.upside):
                raise ValueError("Forecast scenarios must satisfy downside <= central <= upside")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Report:
    report_id: str
    asset_id: str
    version: int
    cutoff: str
    summary: str
    sections: dict[str, Any]
    cited_evidence_ids: list[str]
    quality_checks: dict[str, bool]
    publication_state: PublicationState = "draft"
    published_at: Optional[str] = None
    change_summary: str = ""
    is_fixture: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class GlossaryEntry:
    term_id: str
    version: int
    term: str
    short_definition: str
    why_it_matters: str
    formula: Optional[str]
    example_inputs: dict[str, Any]
    limitation: str
    check_question: str
    check_options: list[str]
    check_answer_index: int
    check_explanation: str
    source_url: str
    reviewed_at: str
    applicability: list[str] = field(default_factory=lambda: ["equity", "commodity"])
    calculator_kind: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class LearningProgress:
    principal_type: str
    principal_id: str
    term_id: str
    version: int
    viewed_at: Optional[str] = None
    saved_at: Optional[str] = None
    attempted_at: Optional[str] = None
    answered_correctly: Optional[bool] = None
    next_review_at: Optional[str] = None
    review_stage: int = 0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
