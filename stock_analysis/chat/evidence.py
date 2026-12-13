from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class AdminContext:
    signal: dict[str, Any] | None = None
    market: dict[str, Any] | None = None
    outlook: dict[str, Any] | None = None
    news: dict[str, Any] | None = None
    ipo_summary: dict[str, Any] | None = None
    valuation_summary: str = ""
    call_tracker_href: str = ""


@dataclass(frozen=True)
class Evidence:
    id: str
    anchor: str
    label: str
    kind: str
    text: str = ""
    refs: tuple[str, ...] = ()
    metric: str = ""
    value: str = ""
    period: str = ""
    basis: str = ""
    links: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class Research:
    asset_id: str
    revision: str
    name: str
    as_of: str
    evidence: tuple[Evidence, ...]
    aliases: tuple[str, ...] = ()
    other_assets: tuple[str, ...] = ()
    asset_type: str = "equity"
    admin: AdminContext | None = None
