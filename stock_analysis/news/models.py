"""Inputs and fetched headlines, with no persistence or web dependencies."""
from dataclasses import dataclass


@dataclass(frozen=True)
class NewsItem:
    item_id: str
    url: str
    title: str
    summary: str
    source_id: str
    source_name: str
    kind: str
    published_at: str
    fingerprint: str


@dataclass(frozen=True)
class AssetContext:
    asset_id: str
    name: str
    asset_type: str
    category: str
    keywords: tuple[str, ...]
    thesis: str
    drivers: tuple[str, ...] = ()
    watch: tuple[str, ...] = ()
    price_note: str | None = None
    recent_move: str | None = None


@dataclass(frozen=True)
class IndexContext:
    index_id: str
    name: str
    price_note: str | None = None
    recent_move: str | None = None
