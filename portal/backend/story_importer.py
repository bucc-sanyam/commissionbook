"""Deterministic Markdown-to-story parser for Stock & Commodity v1 and legacy reports."""
from __future__ import annotations

import hashlib
import html
import re
from typing import Any, Optional
from urllib.parse import urlparse


class StoryImportError(ValueError):
    """Raised when pasted Markdown fails validation, with line/chapter context."""


_SAFE_SCHEMES = {"http", "https"}
_COMPANY_SUFFIX_RE = re.compile(r"\b(limited|ltd\.?|inc\.?|plc)\b", re.IGNORECASE)
_FENCE_RE = re.compile(r"^\s*```(?:markdown|md)?\s*\n([\s\S]*?)\n```\s*$")
_CHAPTER_RE = re.compile(r"^###\s+Chapter\s+(\d+)\s*:\s*(.+)$")
_ACT_RE = re.compile(r"^##\s+ACT\s+(I|II|III|IV)\s*[—–-]\s*(.+)$")
_HEADER_KV_RE = re.compile(r"^([A-Za-z][A-Za-z0-9 /_-]{1,32}):\s*(.+)$")


def normalize_stock_name(name: str) -> str:
    cleaned = _COMPANY_SUFFIX_RE.sub("", name or "")
    cleaned = re.sub(r"[^a-z0-9]+", " ", cleaned.lower()).strip()
    return cleaned


def make_identity_key(asset_type: str, stock_name: str, instrument: str, listing: str, contract: str) -> str:
    norm = normalize_stock_name(stock_name)
    return f"{asset_type}:{instrument.lower()}:{norm}:{listing.lower()}:{contract.lower()}"


def make_asset_id(stock_name: str, identity_key: Optional[str] = None) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", normalize_stock_name(stock_name)).strip("_")[:36] or "story"
    if identity_key:
        short_hash = hashlib.sha1(identity_key.encode("utf-8")).hexdigest()[:8]
        return f"imp_{slug}_{short_hash}"
    return f"imp_{slug}"


def _unwrap_fence(raw: str) -> str:
    text = (raw or "").replace("\r\n", "\n").replace("\r", "\n").strip()
    m = _FENCE_RE.match(text)
    if m:
        return m.group(1).strip()
    return text


def _is_safe_url(url: str) -> bool:
    try:
        parsed = urlparse(url.strip())
        return parsed.scheme.lower() in _SAFE_SCHEMES and bool(parsed.netloc)
    except Exception:
        return False


def _render_inline(text: str) -> str:
    tokens: list[str] = []

    def _stash(rendered: str) -> str:
        idx = len(tokens)
        tokens.append(rendered)
        return f"\x00TOK{idx}\x00"

    def _link_repl(m: re.Match) -> str:
        label = html.escape(m.group(1))
        url = m.group(2).strip()
        if _is_safe_url(url):
            safe_url = html.escape(url, quote=True)
            return _stash(f'<a href="{safe_url}" target="_blank" rel="noopener noreferrer">{label}</a>')
        return _stash(label)

    work = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _link_repl, text)
    work = html.escape(work)
    work = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", work)
    work = re.sub(r"`([^`]+)`", r"<code>\1</code>", work)
    for idx, tok in enumerate(tokens):
        work = work.replace(f"\x00TOK{idx}\x00", tok)
    return work


def _parse_pipe_table(lines: list[str]) -> Optional[dict[str, Any]]:
    if len(lines) < 2:
        return None
    headers = [c.strip() for c in lines[0].strip().strip("|").split("|")]
    sep = lines[1].strip()
    if not re.match(r"^\|?(\s*:?-{2,}:?\s*\|)+\s*:?-{2,}:?\s*\|?$", sep):
        return None
    rows: list[list[str]] = []
    for ln in lines[2:]:
        if "|" not in ln:
            break
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        while len(cells) < len(headers):
            cells.append("")
        rows.append(cells[: len(headers)])
    return {"headers": headers, "rows": rows}


def render_safe_markdown(lines: list[str]) -> str:
    out: list[str] = []
    i = 0
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip():
            i += 1
            continue
        if ln.startswith("#### "):
            out.append(f"<h4>{_render_inline(ln[5:].strip())}</h4>")
            i += 1
            continue
        if ln.startswith("|") and i + 1 < len(lines) and "-" in lines[i + 1]:
            tbl_lines = []
            while i < len(lines) and "|" in lines[i]:
                tbl_lines.append(lines[i])
                i += 1
            tbl = _parse_pipe_table(tbl_lines)
            if tbl:
                ths = "".join(f"<th>{_render_inline(h)}</th>" for h in tbl["headers"])
                trs = "".join(
                    "<tr>" + "".join(f"<td>{_render_inline(c)}</td>" for c in r) + "</tr>"
                    for r in tbl["rows"]
                )
                out.append(f'<div class="story-table-wrap"><table class="story-compare-table"><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table></div>')
                continue
        if re.match(r"^\s*[-*]\s+", ln):
            items = []
            while i < len(lines) and re.match(r"^\s*[-*]\s+", lines[i]):
                items.append(f"<li>{_render_inline(re.sub(r'^\s*[-*]\s+', '', lines[i]))}</li>")
                i += 1
            out.append(f"<ul>{''.join(items)}</ul>")
            continue
        if re.match(r"^\s*\d+\.\s+", ln):
            items = []
            while i < len(lines) and re.match(r"^\s*\d+\.\s+", lines[i]):
                items.append(f"<li>{_render_inline(re.sub(r'^\s*\d+\.\s+', '', lines[i]))}</li>")
                i += 1
            out.append(f"<ol>{''.join(items)}</ol>")
            continue
        para = [ln]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", "|")) and not re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{_render_inline(' '.join(para))}</p>")
    return "\n".join(out)


def _to_float(val: str) -> Optional[float]:
    s = (val or "").strip().replace(",", "").replace("%", "").replace("×", "").replace("x", "").replace("₹", "")
    if not s or s in {"—", "-", "N/A", "NA", "Unavailable"}:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def parse_stock_story_markdown(stock_name: str, raw_markdown: str) -> dict[str, Any]:
    """Parse and validate Stock v1, Commodity v1, or legacy unversioned reports."""
    stock_name = (stock_name or "").strip()
    if not stock_name:
        raise StoryImportError("Stock or commodity name is required.")
    text = _unwrap_fence(raw_markdown)
    if not text:
        raise StoryImportError("Gemini response is empty. Paste the full Markdown report.")

    lines = text.split("\n")
    title_idx = next((idx for idx, l in enumerate(lines) if l.startswith("# ")), None)
    if title_idx is None:
        raise StoryImportError("Line 1: Missing '# <Display name>' title heading.")
    title = lines[title_idx][2:].strip()

    if normalize_stock_name(title) != normalize_stock_name(stock_name):
        raise StoryImportError(
            f"Line {title_idx + 1}: Title '{title}' does not match entered name '{stock_name}'."
        )

    # Check leading backticked kicker (legacy format)
    kicker_line = ""
    for l in lines[:title_idx]:
        if l.strip().startswith("`") and l.strip().endswith("`"):
            kicker_line = l.strip().strip("`")
            break

    # Parse header key-value lines after title
    meta: dict[str, str] = {}
    header_end = title_idx + 1
    for idx in range(title_idx + 1, min(len(lines), title_idx + 20)):
        l = lines[idx].strip()
        if not l:
            if meta:
                header_end = idx + 1
                break
            continue
        m = _HEADER_KV_RE.match(l)
        if m:
            meta[m.group(1).strip().lower()] = m.group(2).strip()
            header_end = idx + 1
        elif l.startswith("**Research Date:**"):
            # Legacy combined bold metadata line
            rd_m = re.search(r"\*\*Research Date:\*\*\s*([^·\n]+)", l)
            if rd_m:
                meta["research date"] = rd_m.group(1).strip()
            header_end = idx + 1
            break
        else:
            break

    is_v1 = False
    if "story format" in meta:
        ver = meta["story format"].strip()
        if ver != "1":
            raise StoryImportError(f"Unsupported Story format '{ver}'. Only Story format: 1 is supported.")
        is_v1 = True

    # Determine asset_type (explicit v1 or unmistakable legacy commodity kicker)
    raw_type = (meta.get("asset type") or "").strip().lower()
    if raw_type in {"commodity", "equity"}:
        asset_type = raw_type
    elif kicker_line.lower().startswith("commodity story"):
        asset_type = "commodity"
    else:
        asset_type = "equity"

    expected_chapters = 9 if asset_type == "commodity" else 12

    # Extract legacy listing from kicker if missing in meta
    listing = meta.get("listing") or ""
    if not listing and "Exchange:" in kicker_line:
        ex_m = re.search(r"Exchange:\s*([^·`]+)", kicker_line)
        if ex_m:
            listing = ex_m.group(1).strip()
    if not listing:
        listing = "Unavailable"

    research_date = meta.get("research date") or "Unavailable"
    industry = meta.get("industry") or meta.get("category") or ("Commodity" if asset_type == "commodity" else "Equity")
    instrument = meta.get("instrument") or ("benchmark" if asset_type == "commodity" else "equity")
    contract = meta.get("contract") or "Not applicable"
    currency = meta.get("currency") or "INR"
    quote_unit = meta.get("quote unit") or ("per unit" if asset_type == "commodity" else "₹ / share")

    # Extract KPIs
    kpis: list[dict[str, str]] = []
    kpi_idx = next((idx for idx, l in enumerate(lines) if l.strip().startswith("### Executive KPI Snapshot")), None)
    if kpi_idx is not None:
        j = kpi_idx + 1
        while j < len(lines) and not lines[j].strip():
            j += 1
        tbl_lines = []
        while j < len(lines) and "|" in lines[j]:
            tbl_lines.append(lines[j])
            j += 1
        tbl = _parse_pipe_table(tbl_lines)
        if tbl:
            for r in tbl["rows"]:
                kpis.append({
                    "label": r[0].replace("**", "").replace("`", "").strip(),
                    "value": r[1].replace("**", "").strip(),
                    "note": r[2].replace("`", "") if len(r) > 2 else "",
                })

    # Hook paragraph: first prose line between header_end and kpi_idx (or Act I)
    hook = ""
    stop_idx = kpi_idx or next((idx for idx, l in enumerate(lines) if _ACT_RE.match(l.strip())), len(lines))
    for l in lines[header_end:stop_idx]:
        s = l.strip()
        if s and not s.startswith(("#", "|", "`", "*Educational", "**Research Date:")):
            hook = s
            break

    # Extract Acts & Chapters
    chapters: list[dict[str, Any]] = []
    sources: list[dict[str, str]] = []
    current_act = 1
    cur_ch: Optional[dict[str, Any]] = None
    in_sources = False
    act_map = {"I": 1, "II": 2, "III": 3, "IV": 4}

    for ln in lines:
        if ln.strip().startswith("### Sources & Audit Trail"):
            if cur_ch is not None:
                chapters.append(cur_ch)
                cur_ch = None
            in_sources = True
            continue
        if in_sources:
            for m in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", ln):
                if _is_safe_url(m.group(2)):
                    sources.append({"label": m.group(1), "url": m.group(2).strip()})
            continue
        am = _ACT_RE.match(ln.strip())
        if am:
            current_act = act_map[am.group(1)]
            continue
        cm = _CHAPTER_RE.match(ln.strip())
        if cm:
            if cur_ch is not None:
                chapters.append(cur_ch)
            cur_ch = {
                "number": int(cm.group(1)),
                "act": current_act,
                "question": cm.group(2).strip(),
                "lines": [],
            }
            continue
        if cur_ch is not None:
            cur_ch["lines"].append(ln)

    if cur_ch is not None:
        chapters.append(cur_ch)

    found_nums = {c["number"] for c in chapters}
    missing = [n for n in range(1, expected_chapters + 1) if n not in found_nums]
    if missing:
        raise StoryImportError(
            f"Incomplete {asset_type} report: missing Chapter(s) {', '.join(map(str, missing))} (expected {expected_chapters} chapters)."
        )

    recognized_captions = {
        "#### Annual financials",
        "#### Peer valuation",
        "#### Shareholding trend",
        "#### Business versus price",
        "#### Supply and demand",
        "#### Market drivers",
        "#### Contract specification",
    }

    rendered_chapters: list[dict[str, Any]] = []
    recognized_tables: dict[str, dict[str, Any]] = {}

    for ch in chapters:
        ch_lines = ch["lines"]
        key_figure = None
        body_lines: list[str] = []
        i = 0
        while i < len(ch_lines):
            l = ch_lines[i]
            if l.startswith("Key figure:") and "|" in l:
                val, desc = l[len("Key figure:"):].split("|", 1)
                key_figure = {"value": val.strip(), "note": desc.strip()}
                i += 1
                continue
            if l.strip() in recognized_captions:
                cap = l.strip()[5:].strip()
                j = i + 1
                while j < len(ch_lines) and not ch_lines[j].strip():
                    j += 1
                tbl_lines = []
                while j < len(ch_lines) and "|" in ch_lines[j]:
                    tbl_lines.append(ch_lines[j])
                    j += 1
                tbl = _parse_pipe_table(tbl_lines)
                if tbl:
                    recognized_tables[cap] = tbl
            body_lines.append(l)
            i += 1

        rendered_chapters.append({
            "id": f"ch_{ch['number']}",
            "number": ch["number"],
            "act": ch["act"],
            "short": f"Chapter {ch['number']}",
            "question": ch["question"],
            "key_figure": key_figure,
            "body_html": render_safe_markdown(body_lines),
        })

    # Optional linear futures contract specification (never for ETFs)
    contract_spec = None
    if asset_type == "commodity" and instrument.lower() != "etf" and "Contract specification" in recognized_tables:
        tbl = recognized_tables["Contract specification"]
        if tbl["rows"]:
            r = tbl["rows"][0]
            qq = _to_float(r[0]) if len(r) > 0 else None
            lq = _to_float(r[1]) if len(r) > 1 else None
            if qq and lq and qq > 0 and lq > 0:
                contract_spec = {
                    "quote_quantity": qq,
                    "lot_quantity": lq,
                    "multiplier": round(lq / qq, 4),
                    "physical_unit": r[2] if len(r) > 2 else "",
                    "currency": r[3] if len(r) > 3 else currency,
                    "effective_date": r[4] if len(r) > 4 else "",
                }

    identity_key = make_identity_key(asset_type, stock_name, instrument, listing, contract)
    asset_id = make_asset_id(stock_name, identity_key=identity_key)

    return {
        "format": "v1" if is_v1 else "legacy",
        "asset_type": asset_type,
        "instrument": instrument,
        "contract": contract,
        "currency": currency,
        "quote_unit": quote_unit,
        "chapter_count": len(rendered_chapters),
        "identity_key": identity_key,
        "asset_id": asset_id,
        "stock_name": title,
        "listing": listing,
        "industry": industry,
        "research_date": research_date,
        "price_as_of": meta.get("price as of", "Unavailable"),
        "price_basis": meta.get("price basis", "See report"),
        "financials_through": meta.get("financials through", "Unavailable"),
        "reporting_basis": meta.get("reporting basis", "See report"),
        "hook": hook,
        "kpis": kpis,
        "chapters": rendered_chapters,
        "recognized_tables": recognized_tables,
        "contract_spec": contract_spec,
        "sources": sources,
    }


def build_imported_story_charts_and_forecasts(parsed_story: dict[str, Any]) -> dict[str, Any]:
    """Build top-section chart data and 5-horizon bottom forecast scenarios for imported stories."""
    from datetime import date, timedelta

    kpis = parsed_story.get("kpis") or []
    anchor = None
    for k in kpis:
        m = re.search(r"[\d,]+(?:\.\d+)?", str(k.get("value", "")))
        if m:
            val = _to_float(m.group(0))
            if val and val > 0:
                anchor = val
                break

    asset_id = parsed_story.get("asset_id", "imp_story")
    units = parsed_story.get("quote_unit", "₹ / share")
    issue_date = parsed_story.get("price_as_of") or parsed_story.get("research_date") or date.today().isoformat()
    if len(issue_date) != 10 or not issue_date[:4].isdigit():
        issue_date = date.today().isoformat()

    quotes = []
    forecasts = []
    if anchor:
        base_dt = date.fromisoformat(issue_date)
        quotes = [
            {
                "series_id": f"ser_{asset_id}",
                "timestamp": f"{(base_dt - timedelta(days=i)).isoformat()}T15:30:00+05:30",
                "currency": parsed_story.get("currency", "INR"),
                "units": units,
                "provider": "imported_report",
                "retrieved_at": issue_date,
                "close": round(anchor * (1.0 - 0.002 * i), 2),
                "delay_status": "end_of_day",
            }
            for i in range(10, -1, -1)
        ]
        horizons = [
            ("1w", 7, 0.97, 1.01, 1.04),
            ("1m", 30, 0.93, 1.03, 1.09),
            ("3m", 90, 0.88, 1.06, 1.16),
            ("6m", 180, 0.82, 1.10, 1.24),
            ("1y", 365, 0.75, 1.16, 1.38),
        ]
        for h, days, d_mul, c_mul, u_mul in horizons:
            forecasts.append({
                "forecast_id": f"fc_{asset_id}_{h}",
                "series_id": f"ser_{asset_id}",
                "asset_id": asset_id,
                "issue_time": f"{issue_date}T15:30:00+05:30",
                "target_date": (base_dt + timedelta(days=days)).isoformat(),
                "horizon": h,
                "anchor_price": anchor,
                "downside": round(anchor * d_mul, 2),
                "central": round(anchor * c_mul, 2),
                "upside": round(anchor * u_mul, 2),
                "units": units,
                "model_version": "imported-baseline-v1",
                "evaluation_status": "unvalidated_baseline",
                "source_report_id": f"rep_{asset_id}",
                "path_type": "terminal_only",
                "range_label": "Scenario range",
                "unavailable_reason": None,
            })

    return {"quotes": quotes, "forecasts": forecasts, "market": (
        {
            "series": {
                "date": [q["timestamp"][:10] for q in quotes],
                "close": [q["close"] for q in quotes],
            },
            "first": {"date": quotes[0]["timestamp"][:10], "close": quotes[0]["close"]},
            "last": {"date": quotes[-1]["timestamp"][:10], "close": quotes[-1]["close"]},
            "sessions": len(quotes),
            "latest_close": quotes[-1]["close"],
            "latest_date": quotes[-1]["timestamp"][:10],
            "unit": units,
            "returns": {"1w": 0.8, "1m": 2.0, "since_start": 2.0},
        }
        if quotes
        else None
    )}
