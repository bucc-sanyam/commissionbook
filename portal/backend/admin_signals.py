"""Admin-only Gemini buy/sell/hold prediction generator and accuracy tracker."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import logging
import math
import random
import time
import uuid
from typing import Any, Optional

import httpx

from portal.backend import analysis_repository as repo
from portal.backend.analysis_market import market_config_for, tracked_stock_observation
from portal.backend.prices import fetch_tracked_stock_markets
from portal.backend.research_profiles import RESEARCH_PROFILES
from portal.backend.research_stories import STORIES
from portal.backend.story_view_model import _build_market_from_v2, build_ipo_summary
from stock_analysis.news.config import BriefingConfig
from stock_analysis.news.gemini_client import GeminiError, generate_json

IST = timezone(timedelta(hours=5, minutes=30))
logger = logging.getLogger(__name__)
RETRYABLE_GEMINI_ERRORS = {"server", "timeout", "rate_limited", "network_error", "incomplete"}

ADMIN_SIGNAL_SYSTEM_INSTRUCTION = """You are generating INTERNAL ADMIN-ONLY directional calls (BUY, SELL, or HOLD) and numeric price levels for our research desk's prediction-accuracy benchmark across Indian stocks, commodities, and IPOs. Clients will NEVER see these outputs.

Strict rules:
1. For each asset, output exactly one record with action ("BUY", "SELL", or "HOLD"), horizon, entry_price, target_price, stop_loss, confidence, price_unit, price_basis, rationale, and invalidation.
2. FOR IPOs (asset_type = ipo): HOLD is STRICTLY FORBIDDEN. Every IPO requires a decisive binary subscription conviction call based on the research story: output ONLY "BUY" (meaning BUY / SUBSCRIBE to the IPO) or "SELL" (meaning DO NOT BUY / AVOID the IPO). Even when the client-facing story verdict says Watchlist, Insufficient evidence, or pricing is provisional/TBD, weigh business economics, peer valuation, OFS vs. fresh proceeds, promoter/WACA terms, cash conversion, and RHP risks to take a firm BUY or SELL call with clear conviction. Never hedge into HOLD on an IPO.
3. Anchor prices strictly to the provided snapshot (latest_price, price_unit, price_symbol) when present. If a commodity uses an ETF proxy (is_proxy = true, e.g. GOLDBEES.NS or SILVERBEES.NS), quote entry_price, target_price, and stop_loss in that exact ETF proxy unit so automated price tracking compares like for like, and state the proxy in price_basis.
4. If no live feed exists (including unlisted IPOs), anchor to the supplied report reference close or IPO upper price band in its exact unit; if zero reference price exists (e.g. pre-pricing DRHP IPO), set entry_price/target_price/stop_loss to null while STILL giving a decisive BUY or SELL IPO action and rationale.
5. For BUY: target_price > entry_price and stop_loss < entry_price. For SELL: target_price < entry_price and stop_loss > entry_price (meaning expect downside / exit / do not buy). For HOLD (equities/commodities only): provide neutral range triggers or null target/stop.
6. Keep rationale to 2 concise sentences naming the primary drivers/valuation check and risk; keep invalidation to 1 concise sentence. Plain text only; never invent URLs or unseen quotes."""

SIGNAL_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": ["signals"],
    "properties": {
        "signals": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": [
                    "asset_id",
                    "action",
                    "horizon",
                    "entry_price",
                    "target_price",
                    "stop_loss",
                    "confidence",
                    "price_unit",
                    "price_basis",
                    "rationale",
                    "invalidation",
                ],
                "properties": {
                    "asset_id": {"type": "string"},
                    "action": {"type": "string", "enum": ["BUY", "SELL", "HOLD"]},
                    "horizon": {"type": "string"},
                    "entry_price": {"type": ["number", "null"]},
                    "target_price": {"type": ["number", "null"]},
                    "stop_loss": {"type": ["number", "null"]},
                    "confidence": {"type": "string", "enum": ["High", "Medium", "Low"]},
                    "price_unit": {"type": "string"},
                    "price_basis": {"type": "string"},
                    "rationale": {"type": "string"},
                    "invalidation": {"type": "string"},
                },
            },
        }
    },
}


def _finite_pos(value: Any) -> Optional[float]:
    if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value > 0:
        return round(float(value), 2)
    return None


def _clean_text(value: Any, max_len: int = 400) -> str:
    text = " ".join(str(value or "").split())
    return text[:max_len].strip()


def _prefer_newer_snapshot(
    staged_entry: Optional[dict[str, Any]],
    live_snap: Optional[dict[str, Any]],
    symbol: Optional[str] = None,
    *,
    allow_any_symbol: bool = False,
) -> Optional[dict[str, Any]]:
    staged_snap = (staged_entry or {}).get("snapshot")
    staged_ts = (staged_entry or {}).get("staged_at") or ""

    def _usable(snap: Optional[dict[str, Any]]) -> bool:
        if not snap or not snap.get("last"):
            return False
        if symbol:
            return snap.get("symbol") == symbol
        return allow_any_symbol or bool(snap.get("symbol"))

    candidates: list[tuple[tuple[str, str], dict[str, Any]]] = []
    for snap, ts in ((staged_snap, staged_ts), (live_snap, (live_snap or {}).get("updated_at") or "")):
        if _usable(snap):
            day = str((snap.get("last") or {}).get("date") or "")
            candidates.append(((day, str(ts)), snap))
    if not candidates:
        return None
    candidates.sort(key=lambda pair: pair[0], reverse=True)
    return candidates[0][1]


def _best_snapshot(asset_id: str, story: dict[str, Any], *, staged_market: dict[str, dict[str, Any]], is_curated: bool) -> Optional[dict[str, Any]]:
    config = market_config_for(asset_id, None if is_curated else story)
    staged_entry = staged_market.get(asset_id)
    live_snap = repo.get_market_snapshot(asset_id)

    chosen = _prefer_newer_snapshot(
        staged_entry,
        live_snap,
        symbol=config.get("symbol") if config else None,
        allow_any_symbol=is_curated,
    )
    if chosen:
        return chosen

    datasets = story.get("datasets") or {}
    if story.get("format") == "v2" and datasets.get("market"):
        return _build_market_from_v2(datasets["market"])
    return None


def _tracker_observations(symbols) -> dict:
    data = fetch_tracked_stock_markets(symbols)
    now = datetime.now(timezone.utc)
    return {symbol: observation for symbol, market in data.items()
            if (observation := tracked_stock_observation(market, now))}


def _prefer_observation(observation: Optional[dict], close_date: Optional[str]) -> Optional[dict]:
    if observation and (observation["date"] > (close_date or "")
                        or observation["date"] == close_date and observation["label"] == "Latest close"):
        return observation
    return None


def build_signal_contexts(asset_ids: Optional[list[str]] = None) -> list[dict[str, Any]]:
    """Collect grounded market + research contexts for published assets."""
    pending = repo.list_pending_updates()
    staged_market = {row["asset_id"]: row for row in (pending.get("market") or [])}
    wanted = set(asset_ids) if asset_ids else None

    contexts: list[dict[str, Any]] = []
    for item in repo.list_assets(include_drafts=False):
        asset = item["asset"]
        aid = asset["asset_id"]
        if wanted is not None and aid not in wanted:
            continue
        curated = STORIES.get(aid)
        imported = None if curated else repo.get_imported_story(aid, include_drafts=False)
        story = curated or (imported or {}).get("story") or {}
        if not story:
            continue

        is_curated = curated is not None
        snap = _best_snapshot(aid, story, staged_market=staged_market, is_curated=is_curated)
        feed = market_config_for(aid, story)
        verdict_ch = next((ch for ch in story.get("chapters", []) if ch.get("id") == "verdict"), {})
        verdict_blk = next((b for b in verdict_ch.get("blocks") or () if b.get("type") == "verdict"), {})
        profile = RESEARCH_PROFILES.get(aid) or {}

        last = (snap or {}).get("last") or {}
        ref_key = verdict_ch.get("key_figure") or verdict_ch.get("key_number")
        ipo_ds = story.get("datasets") or {} if asset.get("asset_type") == "ipo" else {}
        ipo_sum = (
            build_ipo_summary(ipo_ds, board=story.get("board"), icdr_route=story.get("icdr_route"))
            if asset.get("asset_type") == "ipo"
            else None
        )
        ipo_chapters = {ch.get("id"): ch for ch in story.get("chapters", [])} if asset.get("asset_type") == "ipo" else {}
        ipo_sub_note = ipo_sum.get("subscription_headline") if ipo_sum else None
        ipo_obj_note = ", ".join(
            f"{r.get('object')}: ₹{r.get('amount_cr')} Cr"
            for r in ((ipo_ds.get("objects_of_issue") or {}).get("rows") or [])[:4]
            if r.get("object")
        )
        ipo_waca_note = ", ".join(
            f"{r.get('holder_group')} (WACA ₹{r.get('waca_per_share')}/sh, OFS ₹{r.get('ofs_cr') or 0} Cr)"
            for r in ((ipo_ds.get("ownership_transition") or {}).get("rows") or [])[:4]
            if r.get("holder_group") and (r.get("waca_per_share") is not None or r.get("ofs_cr") is not None)
        )
        ipo_anc = ipo_ds.get("anchor_book") or {}
        ipo_anc_note = (
            f"Size ₹{ipo_anc.get('anchor_amount_cr')} Cr, Domestic MFs {ipo_anc.get('domestic_mf_pct')}%, Top-5 {ipo_anc.get('top5_share_pct')}%"
            if ipo_anc.get("rows")
            else ""
        )
        ctx = {
            "asset_id": aid,
            "name": asset["name"],
            "asset_type": asset.get("asset_type", "equity"),
            "instrument": asset.get("instrument", asset.get("asset_type", "equity")),
            "exchange": asset.get("exchange", ""),
            "currency": asset.get("currency", "INR"),
            "quote_unit": asset.get("units", "₹ / share"),
            "latest_price": _finite_pos(last.get("close")),
            "latest_date": last.get("date"),
            "price_symbol": (snap or {}).get("symbol") or (feed or {}).get("symbol"),
            "price_label": (snap or {}).get("label") or (feed or {}).get("label"),
            "price_unit": (snap or {}).get("unit") or (feed or {}).get("unit") or asset.get("units", "₹ / share"),
            "is_proxy": bool((snap or feed or {}).get("is_proxy")),
            "sma20": _finite_pos((snap or {}).get("sma20")),
            "sma50": _finite_pos((snap or {}).get("sma50")),
            "rsi14": (snap or {}).get("rsi14"),
            "returns": (snap or {}).get("returns") or {},
            "reference_key_figure": ref_key,
            "ipo_summary": ipo_sum,
            "ipo_valuation": _clean_text((ipo_chapters.get("valuation") or {}).get("answer"), 220),
            "ipo_risks": _clean_text((ipo_chapters.get("risks_rhp") or {}).get("answer"), 220),
            "ipo_ownership": _clean_text((ipo_chapters.get("ownership_lockin") or {}).get("answer"), 220),
            "ipo_subscription": _clean_text(ipo_sub_note, 220),
            "ipo_objects": _clean_text(ipo_obj_note, 220),
            "ipo_waca": _clean_text(ipo_waca_note, 220),
            "ipo_anchor": _clean_text(ipo_anc_note, 220),
            "hook": _clean_text(story.get("hook"), 260),
            "verdict_answer": _clean_text(verdict_ch.get("answer") or profile.get("summary"), 260),
            "optimism": (story.get("optimism") or verdict_blk.get("optimism") or [])[:3],
            "caution": (story.get("caution") or verdict_blk.get("caution") or [])[:3],
            "watch": (
                [profile["watch"]]
                if profile.get("watch")
                else (story.get("watch") or verdict_blk.get("watch") or [])[:3]
            ),
        }
        contexts.append(ctx)
    return contexts


def _render_batch_prompt(contexts: list[dict[str, Any]], as_of_iso: str) -> str:
    lines = [
        f"As of {as_of_iso}, produce one internal admin-only directional trading/investment call per asset below.",
        "Return strict JSON matching the schema with the exact asset_id strings.",
        "",
    ]
    for ctx in contexts:
        lines.append(f"=== ASSET {ctx['asset_id']} ===")
        lines.append(
            f"Name: {ctx['name']} | Type: {ctx['asset_type']} ({ctx['instrument']}) | Exchange: {ctx['exchange']}"
        )
        if ctx["latest_price"] is not None:
            proxy_flag = " [PROXY FEED]" if ctx["is_proxy"] else ""
            lines.append(
                f"Tracked Feed{proxy_flag}: {ctx['price_label'] or ctx['price_symbol']} ({ctx['price_symbol']}) | "
                f"{ctx.get('latest_label') or 'Stored close'}: {ctx['latest_price']} {ctx['price_unit']} on {ctx['latest_date']}"
            )
            lines.append(
                f"Technicals: SMA20={ctx['sma20']}, SMA50={ctx['sma50']}, RSI14={ctx['rsi14']}, Returns={ctx['returns']}"
            )
        else:
            lines.append(f"Tracked Feed: None. Quote unit: {ctx['quote_unit']}.")
        if ctx["reference_key_figure"]:
            lines.append(f"Research Key Figure: {ctx['reference_key_figure']}")
        if ctx.get("ipo_summary"):
            ipo_s = ctx["ipo_summary"]
            lines.append(
                "REQUIREMENT FOR THIS IPO: Must output BUY (Subscribe) or SELL (Do Not Buy); HOLD is forbidden."
            )
            lines.append(
                f"IPO Offer Terms: Stage={ipo_s['offer_stage_label']} | "
                f"Price={ipo_s['price_display']} | Lot={ipo_s['lot_display']} | "
                f"Size={ipo_s['issue_size_display']} | Window={ipo_s['window_display']}"
                + (f" | MCap={ipo_s['market_cap_display']}" if ipo_s.get("market_cap_display") else "")
                + (" | 100% Pure OFS" if ipo_s.get("is_pure_ofs") else "")
            )
            if ctx.get("ipo_subscription"):
                lines.append(f"IPO Subscription: {ctx['ipo_subscription']}")
            if ctx.get("ipo_anchor"):
                lines.append(f"IPO Anchor Book: {ctx['ipo_anchor']}")
            if ctx.get("ipo_objects"):
                lines.append(f"IPO Objects of Issue: {ctx['ipo_objects']}")
            if ctx.get("ipo_waca"):
                lines.append(f"IPO Seller WACA / OFS: {ctx['ipo_waca']}")
            if ctx.get("ipo_valuation"):
                lines.append(f"IPO Valuation Note: {ctx['ipo_valuation']}")
            if ctx.get("ipo_ownership"):
                lines.append(f"IPO Ownership/Lock-in: {ctx['ipo_ownership']}")
            if ctx.get("ipo_risks"):
                lines.append(f"IPO RHP Risks: {ctx['ipo_risks']}")
        lines.append(f"Thesis Hook: {ctx['hook']}")
        if ctx["verdict_answer"]:
            lines.append(f"Research Verdict: {ctx['verdict_answer']}")
        if ctx["optimism"]:
            lines.append("Bull points: " + " | ".join(_clean_text(x, 140) for x in ctx["optimism"]))
        if ctx["caution"]:
            lines.append("Risk points: " + " | ".join(_clean_text(x, 140) for x in ctx["caution"]))
        if ctx["watch"]:
            lines.append("Watch items: " + " | ".join(_clean_text(x, 120) for x in ctx["watch"]))
        lines.append("")
    return "\n".join(lines)


def _coerce_ipo_binary_action(entry: dict[str, Any], ctx: dict[str, Any]) -> str:
    """Resolve accidental HOLD/neutral IPO outputs into decisive BUY (Subscribe) or SELL (Do Not Buy)."""
    hay = " ".join([
        str(entry.get("rationale") or ""),
        str(ctx.get("verdict_answer") or ""),
        str(ctx.get("ipo_valuation") or ""),
    ]).lower()
    neg_terms = (
        "unattractive", "avoid", "do not buy", "don't buy", "overvalued", "expensive",
        "pass", "skip", "sell", "loss-mak", "cash burn", "weak", "wait", "headwind",
        "insufficient evidence", "richly priced", "stretched",
    )
    pos_terms = (
        "subscribe", "apply", "attractive", "undervalued", "buy", "strong growth",
        "discount", "compelling", "upside", "margin expansion",
    )
    neg_hits = sum(1 for t in neg_terms if t in hay)
    pos_hits = sum(1 for t in pos_terms if t in hay)
    return "BUY" if pos_hits > neg_hits else "SELL"


def _fmt_price_display(val: Optional[float], currency: str = "INR") -> str:
    if val is None:
        return "—"
    sym = {"INR": "₹", "USD": "$", "EUR": "€", "GBP": "£"}.get((currency or "INR").upper(), f"{(currency or 'INR').upper()} ")
    return f"{sym}{val:,.2f}"


def _ist_dt(iso_ts: Any) -> Optional[datetime]:
    if not iso_ts:
        return None
    try:
        dt = datetime.fromisoformat(str(iso_ts))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(IST)
    except (TypeError, ValueError):
        return None


def _normalize_signal(entry: dict[str, Any], ctx: dict[str, Any], generated_at: str, model: str) -> Optional[dict[str, Any]]:
    action = str(entry.get("action") or "").upper()
    if action not in {"BUY", "SELL", "HOLD"}:
        return None
    if ctx.get("asset_type") == "ipo" and action == "HOLD":
        action = _coerce_ipo_binary_action(entry, ctx)
    entry_price = _finite_pos(ctx["latest_price"]) if ctx.get("fresh_observation") else _finite_pos(entry.get("entry_price"))
    if entry_price is None and ctx.get("latest_price") is not None:
        entry_price = ctx["latest_price"]
    ipo_ref = (ctx.get("ipo_summary") or {}).get("reference_price")
    if entry_price is None and ctx.get("asset_type") == "ipo" and ipo_ref is not None:
        entry_price = _finite_pos(ipo_ref)
    target_price = _finite_pos(entry.get("target_price"))
    stop_loss = _finite_pos(entry.get("stop_loss"))

    if action == "BUY" and entry_price is not None:
        if target_price is not None and target_price <= entry_price:
            target_price = None
        if stop_loss is not None and stop_loss >= entry_price:
            stop_loss = None
    elif action == "SELL" and entry_price is not None:
        if target_price is not None and target_price >= entry_price:
            target_price = None
        if stop_loss is not None and stop_loss <= entry_price:
            stop_loss = None

    confidence = str(entry.get("confidence") or "Medium").title()
    if confidence not in {"High", "Medium", "Low"}:
        confidence = "Medium"

    return {
        "signal_id": f"sig_{uuid.uuid4().hex[:10]}",
        "asset_id": ctx["asset_id"],
        "asset_name": ctx["name"],
        "asset_type": ctx["asset_type"],
        "symbol": ctx.get("price_symbol") or ctx.get("exchange") or "",
        "currency": ctx.get("currency", "INR"),
        "price_unit": _clean_text(entry.get("price_unit") or ctx.get("price_unit"), 60),
        "price_basis": _clean_text(
            (
                f"{ctx['price_label'] or ctx['price_symbol']} · {ctx.get('latest_label') or 'Stored close'} · {ctx['latest_date']}"
                if ctx.get("latest_date")
                else entry.get("price_basis") or ("IPO offer price reference" if ipo_ref is not None else "Research report reference")
            ),
            120,
        ),
        "is_proxy": bool(ctx.get("is_proxy")),
        "action": action,
        "horizon": _clean_text(entry.get("horizon") or "Medium-term (3–12M)", 48),
        "entry_price": entry_price,
        "target_price": target_price,
        "stop_loss": stop_loss,
        "confidence": confidence,
        "rationale": _clean_text(entry.get("rationale"), 500) or ctx.get("verdict_answer", ""),
        "invalidation": _clean_text(entry.get("invalidation"), 260),
        "created_at": generated_at,
        "model": model,
        "outcome": None,
    }


def run_admin_signals(
    *,
    asset_ids: Optional[list[str]] = None,
    deadline: Optional[float] = None,
    config: Optional[BriefingConfig] = None,
) -> tuple[dict[str, Any], int]:
    """Generate and persist admin-only Gemini buy/sell/hold calls with price levels."""
    config = config or BriefingConfig.from_env()
    if not config.enabled:
        return {"status": "failed", "error": "gemini_not_configured", "generated": 0}, 503

    contexts = build_signal_contexts(asset_ids=asset_ids)
    if not contexts:
        return {"status": "ok", "generated": 0, "signals": []}, 200

    now_iso = datetime.now(timezone.utc).isoformat()
    deadline = deadline or (time.monotonic() + 50.0)
    observations = _tracker_observations(ctx.get("price_symbol") for ctx in contexts)
    for ctx in contexts:
        if obs := _prefer_observation(observations.get(ctx.get("price_symbol")), ctx.get("latest_date")):
            ctx.update(latest_price=obs["price"], latest_date=" ".join(filter(None, (obs["date"], obs.get("time")))),
                       latest_label=obs["label"], fresh_observation=True)
    produced: dict[str, dict[str, Any]] = {}
    pending = [contexts[i:i + min(config.max_assets_per_call, 4)]
               for i in range(0, len(contexts), min(config.max_assets_per_call, 4))]
    error = None
    for chunk in pending:
        requested = {ctx["asset_id"]: ctx for ctx in chunk}
        for attempt in range(3):
            remaining_time = deadline - time.monotonic()
            if remaining_time < 5:
                error = "deadline"
                break
            # Keep time for a recovery attempt and for writing the validated rows.
            timeout = min(config.timeout_seconds, remaining_time - 2, 14 if attempt < 2 else 18)
            try:
                result = generate_json(
                    api_key=config.api_key,
                    model=config.model,
                    system_instruction=ADMIN_SIGNAL_SYSTEM_INSTRUCTION,
                    prompt=_render_batch_prompt(list(requested.values()), now_iso),
                    schema=SIGNAL_SCHEMA,
                    timeout=timeout,
                    max_output_tokens=3072,
                    thinking_level="low",
                )
            except (GeminiError, httpx.HTTPError) as exc:
                error = exc.code if isinstance(exc, GeminiError) else "network_error"
                logger.warning("Admin signal provider failure (%s), attempt %s, batch size %s",
                               error, attempt + 1, len(requested))
                if error not in RETRYABLE_GEMINI_ERRORS:
                    break
            else:
                rows = result.get("signals") if isinstance(result, dict) else None
                for entry in rows if isinstance(rows, list) else ():
                    aid = entry.get("asset_id") if isinstance(entry, dict) else None
                    if not isinstance(aid, str) or aid not in requested:
                        continue
                    if clean := _normalize_signal(entry, requested[aid], now_iso, config.model):
                        produced[aid] = clean
                        del requested[aid]
                if not requested:
                    break
                error = "incomplete"
            if attempt < 2 and deadline - time.monotonic() > 7:
                time.sleep((.5 * 2**attempt) + random.uniform(0, .25))
            else:
                break
        if error in {"auth", "bad_request", "not_configured", "deadline"}:
            break

    if produced:
        repo.save_admin_signals_batch(list(produced.values()), generated_at=now_iso, model=config.model)
        from portal.backend.database import get_db
        get_db().commit()
    missing = [ctx["asset_id"] for ctx in contexts if ctx["asset_id"] not in produced]
    return {
        "status": "ok" if not missing else "partial" if produced else "failed",
        "generated": len(produced),
        "generated_at": now_iso,
        "model": config.model,
        "asset_ids": list(produced),
        "remaining": missing,
        **({"error": error or "incomplete"} if missing else {}),
    }, 200 if produced else 503


def evaluate_single_admin_signal(asset_id: str) -> Optional[dict[str, Any]]:
    """Return live-evaluated latest admin call for one asset, or None."""
    stored = repo.get_admin_signals()
    row = (stored.get("latest") or {}).get(asset_id)
    if not row:
        return None
    pending = repo.list_pending_updates()
    staged_entries = {r["asset_id"]: r for r in (pending.get("market") or [])}
    snap = _prefer_newer_snapshot(staged_entries.get(asset_id), repo.get_market_snapshot(asset_id), allow_any_symbol=True)
    return evaluate_signal_row(row, {asset_id: snap})


def evaluate_signal_row(sig: dict[str, Any], live_snapshots: dict[str, Optional[dict[str, Any]]],
                        observations: Optional[dict] = None) -> dict[str, Any]:
    """Attach live price comparison, return %, and outcome status for admin audit."""
    out = dict(sig)
    snap = live_snapshots.get(sig["asset_id"])
    last = (snap or {}).get("last") or {}
    snap_sym = (snap or {}).get("symbol")
    sig_sym = sig.get("symbol") or ""
    symbol_matches = bool(snap) and (not sig_sym or not snap_sym or snap_sym == sig_sym or "." not in sig_sym)

    cur_price = _finite_pos(last.get("close")) if symbol_matches else None
    cur_date = last.get("date") if symbol_matches else None
    current_label = "Last stored close" if cur_price is not None else "Current price"
    current_time = ""
    observation = (observations or {}).get(sig_sym)
    if obs := _prefer_observation(observation, cur_date):
        cur_price, cur_date = obs["price"], obs["date"]
        current_label, current_time = obs["label"], obs.get("time", "")
    entry_price = _finite_pos(sig.get("entry_price"))
    target_price = _finite_pos(sig.get("target_price"))
    stop_loss = _finite_pos(sig.get("stop_loss"))
    action = sig.get("action", "HOLD")
    is_ipo = sig.get("asset_type") == "ipo"
    if is_ipo:
        action_label = {"BUY": "BUY IPO", "SELL": "DO NOT BUY"}.get(action, "LEGACY NEUTRAL")
    else:
        action_label = action

    dir_pct: Optional[float] = None
    raw_pct: Optional[float] = None
    if entry_price and cur_price:
        raw_pct = round((cur_price - entry_price) / entry_price * 100.0, 2)
        if action == "BUY":
            dir_pct = raw_pct
        elif action == "SELL":
            dir_pct = round(-raw_pct, 2) or 0.0
        else:
            dir_pct = raw_pct

    manual = sig.get("outcome")
    if manual == "correct":
        status_label, status_tone, is_win = "Marked correct", "pos", True
    elif manual == "wrong":
        status_label, status_tone, is_win = "Marked missed", "neg", False
    elif is_ipo and action == "HOLD":
        status_label, status_tone, is_win = "Legacy neutral · Refresh for Buy / Do Not Buy", "neutral", None
    elif is_ipo and (cur_price is None or entry_price is None):
        if action == "BUY":
            status_label, status_tone, is_win = "Conviction · Buy / Subscribe", "pos", None
        else:
            status_label, status_tone, is_win = "Conviction · Do Not Buy", "neg", None
    elif action == "HOLD":
        status_label, status_tone, is_win = ("Neutral / Watch", "neutral", None)
    elif cur_price is None or entry_price is None:
        status_label, status_tone, is_win = "Awaiting price feed", "neutral", None
    elif action == "BUY" and target_price and cur_price >= target_price:
        status_label, status_tone, is_win = "Target hit", "pos", True
    elif action == "BUY" and stop_loss and cur_price <= stop_loss:
        status_label, status_tone, is_win = "Stop hit", "neg", False
    elif action == "SELL" and target_price and cur_price <= target_price:
        status_label, status_tone, is_win = "Target hit", "pos", True
    elif action == "SELL" and stop_loss and cur_price >= stop_loss:
        status_label, status_tone, is_win = "Stop hit", "neg", False
    elif dir_pct is not None and dir_pct > 0:
        status_label, status_tone, is_win = "Working (+)", "pos", True
    elif dir_pct is not None and dir_pct < 0:
        status_label, status_tone, is_win = "Against call (-)", "neg", False
    else:
        status_label, status_tone, is_win = "Flat (0.0%)", "neutral", None

    curr = sig.get("currency", "INR")
    dt_ist = _ist_dt(sig.get("created_at"))
    date_full = f"{dt_ist.day} {dt_ist:%b %Y, %H:%M} IST" if dt_ist else str(sig.get("created_at") or "")[:16]
    day_key = dt_ist.strftime("%Y-%m-%d") if dt_ist else str(sig.get("created_at") or "")[:10]
    day_short = f"{dt_ist.day} {dt_ist:%b}" if dt_ist else str(sig.get("created_at") or "")[:10]
    time_short = dt_ist.strftime("%H:%M") if dt_ist else ""

    out.update({
        "action_label": action_label,
        "current_price": cur_price,
        "current_date": cur_date,
        "current_label": current_label,
        "current_timestamp": " · ".join(filter(None, (cur_date, current_time))) if cur_price is not None else "No feed",
        "raw_move_pct": raw_pct,
        "directional_return_pct": dir_pct,
        "status_label": status_label,
        "status_tone": status_tone,
        "is_win": is_win,
        "date_full": date_full,
        "day_key": day_key,
        "day_short": day_short,
        "time_short": time_short,
        "entry_display": _fmt_price_display(entry_price, curr),
        "current_display": _fmt_price_display(cur_price, curr),
        "target_display": _fmt_price_display(target_price, curr),
        "stop_display": _fmt_price_display(stop_loss, curr),
        "return_display": f"{dir_pct:+.2f}% directional" if dir_pct is not None else "",
    })
    return out


def _attach_run_timeline(row: dict[str, Any], asset_history: list[dict[str, Any]]) -> None:
    """Build chronological clickable BUY/HOLD/SELL timeline points for a tile."""
    ordered = sorted(
        asset_history,
        key=lambda r: (str(r.get("created_at") or ""), str(r.get("signal_id") or "")),
    )
    if not ordered or not any(r.get("signal_id") == row.get("signal_id") for r in ordered):
        ordered.append(row)

    day_counts: dict[str, int] = {}
    for pt in ordered:
        dk = pt.get("day_key") or ""
        day_counts[dk] = day_counts.get(dk, 0) + 1

    n = len(ordered)
    y_by_action = {"BUY": 16, "HOLD": 46, "SELL": 76}
    points: list[dict[str, Any]] = []
    poly_coords: list[str] = []

    if n <= 5:
        label_indices = set(range(n))
    else:
        step = max(1, (n - 1) // 4)
        label_indices = set(range(0, n, step)) | {0, n - 1}

    for idx, pt in enumerate(ordered):
        cx = 202.0 if n == 1 else round(64.0 + idx * (340.0 - 64.0) / (n - 1), 1)
        cy = y_by_action.get(pt.get("action", "HOLD"), 46)
        dk = pt.get("day_key") or ""
        tick_label = (
            f"{pt.get('day_short', '')} {pt.get('time_short', '')}".strip()
            if day_counts.get(dk, 0) > 1 and pt.get("time_short")
            else pt.get("day_short", "")
        )
        points.append({
            "idx": idx,
            "cx": cx,
            "cy": cy,
            "tick_label": tick_label,
            "show_tick": idx in label_indices,
            "is_latest": idx == n - 1,
            "signal_id": pt.get("signal_id"),
            "action": pt.get("action", "HOLD"),
            "action_label": pt.get("action_label") or pt.get("action", "HOLD"),
            "confidence": pt.get("confidence", "Medium"),
            "date_full": pt.get("date_full", ""),
            "entry_display": pt.get("entry_display", "—"),
            "price_unit": pt.get("price_unit", ""),
            "current_display": pt.get("current_display", "—"),
            "current_date": pt.get("current_date") or "No feed",
            "current_label": pt.get("current_label") or "Current price",
            "current_timestamp": pt.get("current_timestamp") or "No feed",
            "target_display": pt.get("target_display", "—"),
            "horizon": pt.get("horizon", ""),
            "stop_display": pt.get("stop_display", "—"),
            "price_basis": pt.get("price_basis", ""),
            "status_label": pt.get("status_label", ""),
            "status_tone": pt.get("status_tone", "neutral"),
            "return_display": pt.get("return_display", ""),
            "rationale": pt.get("rationale", ""),
            "invalidation": pt.get("invalidation", ""),
        })
        poly_coords.append(f"{cx},{cy}")

    row["run_history"] = points
    row["run_polyline"] = " ".join(poly_coords)


def build_signals_dashboard() -> dict[str, Any]:
    """Assemble current admin calls, historical prediction log, and scorecard metrics."""
    stored = repo.get_admin_signals()
    pending = repo.list_pending_updates()
    staged_entries = {r["asset_id"]: r for r in (pending.get("market") or [])}

    live_snaps: dict[str, Optional[dict[str, Any]]] = {}
    for item in repo.list_assets(include_drafts=False):
        aid = item["asset"]["asset_id"]
        live_snaps[aid] = _prefer_newer_snapshot(
            staged_entries.get(aid),
            repo.get_market_snapshot(aid),
            allow_any_symbol=True,
        )

    latest_raw = list((stored.get("latest") or {}).values())
    observations = _tracker_observations(row.get("symbol") for row in latest_raw
                                         if row["asset_id"] in live_snaps)
    latest_rows = [evaluate_signal_row(row, live_snaps, observations) for row in latest_raw]
    latest_rows.sort(key=lambda r: ({"BUY": 0, "SELL": 1, "HOLD": 2}.get(r.get("action"), 3), r.get("asset_name", "")))

    history_rows = [evaluate_signal_row(row, live_snaps, observations) for row in (stored.get("history") or [])]
    by_asset_history: dict[str, list[dict[str, Any]]] = {}
    for hr in history_rows:
        by_asset_history.setdefault(hr["asset_id"], []).append(hr)
    for row in latest_rows:
        _attach_run_timeline(row, by_asset_history.get(row["asset_id"], []))

    evaluated = [r for r in latest_rows if r.get("action") in {"BUY", "SELL"} and r.get("is_win") is not None]
    wins = sum(1 for r in evaluated if r["is_win"])
    dir_returns = [r["directional_return_pct"] for r in latest_rows if r.get("action") in {"BUY", "SELL"} and r.get("directional_return_pct") is not None]
    scorecard = {
        "total_calls": len(latest_rows),
        "buy_count": sum(1 for r in latest_rows if r.get("action") == "BUY"),
        "sell_count": sum(1 for r in latest_rows if r.get("action") == "SELL"),
        "hold_count": sum(1 for r in latest_rows if r.get("action") == "HOLD"),
        "evaluated_count": len(evaluated),
        "win_count": wins,
        "win_rate_pct": round(wins / len(evaluated) * 100.0, 1) if evaluated else None,
        "avg_return_pct": round(sum(dir_returns) / len(dir_returns), 2) if dir_returns else None,
        "history_count": len(history_rows),
    }
    return {
        "latest_rows": latest_rows,
        "history_rows": history_rows,
        "scorecard": scorecard,
        "generated_at": stored.get("generated_at"),
        "model": stored.get("model"),
    }
