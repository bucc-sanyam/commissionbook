from dataclasses import dataclass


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
