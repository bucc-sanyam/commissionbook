import json
import logging
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from functools import lru_cache
import httpx
from flask import g, has_app_context

logger = logging.getLogger("commission.prices")

IST = timezone(timedelta(hours=5, minutes=30))
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
]

# Common Indian company names and abbreviations mapped to NSE/BSE ticker symbols
KNOWN_TICKERS: dict[str, str] = {
    "TECHNOCRAFT": "TECHNOCRAF",
    "TECHNOCRAFT VENTURES": "TECHNOCRAF",
    "TECHNOCRAFT VENTURES LIMITED": "TECHNOCRAF",
    "TECHNOCRAFT VENTURES LTD": "TECHNOCRAF",
    "TECHNOCRAF": "TECHNOCRAF",
    "TECHNOCRAFT INDUSTRIES": "TIIL",
    "TECHNOCRAFT INDUSTRIES INDIA": "TIIL",
    "TECHNOCRAFT INDUSTRIES (INDIA)": "TIIL",
    "TECHNOCRAFT IND": "TIIL",
    "TIIL": "TIIL",
    "SBC": "SBC",
    "SBC EXPORTS": "SBC",
    "SBC EXPORTS LIMITED": "SBC",
    "SBC EXPORTS LTD": "SBC",
    "RELIANCE": "RELIANCE",
    "RELIANCE INDUSTRIES": "RELIANCE",
    "TCS": "TCS",
    "TATA CONSULTANCY": "TCS",
    "TATA CONSULTANCY SERVICES": "TCS",
    "INFOSYS": "INFY",
    "INFY": "INFY",
    "WIPRO": "WIPRO",
    "HDFC": "HDFCBANK",
    "HDFC BANK": "HDFCBANK",
    "HDFCBANK": "HDFCBANK",
    "ICICI": "ICICIBANK",
    "ICICI BANK": "ICICIBANK",
    "ICICIBANK": "ICICIBANK",
    "SBI": "SBIN",
    "STATE BANK OF INDIA": "SBIN",
    "SBIN": "SBIN",
    "BHARTI AIRTEL": "BHARTIARTL",
    "AIRTEL": "BHARTIARTL",
    "ITC": "ITC",
    "LT": "LT",
    "LARSEN": "LT",
    "LARSEN & TOUBRO": "LT",
    "LARSEN AND TOUBRO": "LT",
    "KOTAK": "KOTAKBANK",
    "KOTAK MAHINDRA BANK": "KOTAKBANK",
    "AXIS": "AXISBANK",
    "AXIS BANK": "AXISBANK",
    "MARUTI": "MARUTI",
    "MARUTI SUZUKI": "MARUTI",
    "TATA MOTORS": "TATAMOTORS",
    "TATAMOTORS": "TATAMOTORS",
    "TATA STEEL": "TATASTEEL",
    "ASIAN PAINTS": "ASIANPAINT",
    "ASIAN PAINT": "ASIANPAINT",
    "HCL TECH": "HCLTECH",
    "HCL TECHNOLOGIES": "HCLTECH",
    "SUN PHARMA": "SUNPHARMA",
    "BAJAJ FINANCE": "BAJFINANCE",
    "BAJAJ FINSERV": "BAJAJFINSV",
    "TITAN": "TITAN",
    "TITAN COMPANY": "TITAN",
    "ADANI ENTERPRISES": "ADANIENT",
    "ADANI PORTS": "ADANIPORTS",
    "ADANI POWER": "ADANIPOWER",
    "ZOMATO": "ZOMATO",
    "PAYTM": "PAYTM",
    "ONE97": "PAYTM",
    "JIO FINANCIAL": "JIOFIN",
    "JIO FINANCIAL SERVICES": "JIOFIN",
    "IREDA": "IREDA",
    "TRENT": "TRENT",
    "BEL": "BEL",
    "BHARAT ELECTRONICS": "BEL",
    "HAL": "HAL",
    "HINDUSTAN AERONAUTICS": "HAL",
    "COAL INDIA": "COALINDIA",
    "NTPC": "NTPC",
    "ONGC": "ONGC",
    "POWER GRID": "POWERGRID",
    "BLS": "BLS",
    "BLS POLYMERS": "BLSPOLY",
    "BLS POLYMERS LIMITED": "BLSPOLY",
    "BLS POLYMERS LTD": "BLSPOLY",
    "BLS INTERNATIONAL": "BLS",
    "BLS INTERNATIONAL SERVICES": "BLS",
}


TICKER = re.compile(r"[A-Z0-9][A-Z0-9&-]{0,31}(?:\.(?:NS|BO))?")
RANGES = {"1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "20y", "max"}
INTERVALS = {"1m", "5m", "15m", "30m", "1h", "1d", "1wk", "1mo"}


def resolve_ticker_candidates(raw_name: str, alias_map: dict | None = None) -> list[str]:
    """Prefer a configured alias or known issuer to guessing from its first word."""
    raw = raw_name.strip().upper()
    canonical = (alias_map or {}).get(raw, raw).strip().upper()
    canonical = re.sub(r"\s+(?:LIMITED|LTD)\.?$", "", canonical)
    ticker = KNOWN_TICKERS.get(canonical, canonical.replace(" ", ""))
    return [ticker] if TICKER.fullmatch(ticker) else []


def _exchange_symbols(ticker):
    if ticker.endswith((".BO", ".NS")):
        return [ticker]
    if ticker.isdigit():
        return [ticker + ".BO"]
    return [ticker + ".NS", ticker + ".BO"]


def _chart_result(ticker, range_str, interval):
    limit = 2 * 1024 * 1024
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
    try:
        with httpx.stream(
            "GET", url, params={"range": range_str, "interval": interval},
            headers={"User-Agent": USER_AGENTS[0], "Accept-Encoding": "identity"},
            follow_redirects=False, timeout=2.5,
        ) as response:
            if response.status_code != 200:
                return None
            data = bytearray()
            for chunk in response.iter_bytes(chunk_size=65536):
                if len(data) + len(chunk) > limit:
                    return None
                data.extend(chunk)
        result = json.loads(data)["chart"]["result"][0]
        if result["meta"]["symbol"].upper() == ticker:
            return result
    except (httpx.HTTPError, ValueError, KeyError, TypeError, IndexError, AttributeError):
        pass
    return None


def _market_price(value):
    if type(value) not in (int, float) or not 0 < value < 1e12:
        return None
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def fetch_stock_quote(raw_symbol: str, alias_map: dict | None = None) -> dict | None:
    """Fetch current and previous closing prices for the same exchange instrument."""
    for candidate in resolve_ticker_candidates(raw_symbol, alias_map):
        for ticker in _exchange_symbols(candidate):
            result = _chart_result(ticker, "1d", "1d")
            if result is None:
                continue
            meta = result["meta"]
            current = _market_price(meta.get("regularMarketPrice"))
            if current is None:
                quotes = (result.get("indicators") or {}).get("quote") or [{}]
                closes = quotes[0].get("close") or []
                current = next((p for v in reversed(closes) if (p := _market_price(v)) is not None), None)
            prev = _market_price(meta.get("previousClose")) or _market_price(meta.get("chartPreviousClose"))
            if not current or not prev:
                continue
            change = current - prev
            change_pct = (change / prev * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            return {
                "stock": raw_symbol, "ticker": candidate.removesuffix(".NS").removesuffix(".BO"),
                "current_price": current, "previous_close": prev, "change": change, "change_pct": change_pct,
            }
    return None


def get_all_held_stocks(db) -> list[str]:
    """Retrieve all unique stock symbols currently held in client_shares or open trades."""
    query = """
        SELECT DISTINCT UPPER(TRIM(stock)) AS stock FROM (
            SELECT stock FROM client_shares WHERE stock IS NOT NULL AND quantity > 0
            UNION
            SELECT stock FROM trades WHERE (sell_price IS NULL OR sell_date IS NULL) AND stock IS NOT NULL AND stock != ''
        ) AS positions
    """
    rows = db.execute(query).fetchall()
    return [row["stock"].strip().upper() for row in rows if row.get("stock")]


def invalidate_prices_cache():
    if has_app_context():
        g.pop("stock_prices", None)


def is_market_hours(dt: datetime | None = None) -> bool:
    """Check if current time is within Indian stock market trading hours (Mon-Fri 09:15 to 15:45 IST)."""
    if dt is None:
        dt = datetime.now(IST)
    if dt.tzinfo is not None:
        dt = dt.astimezone(IST)
    # Monday is 0, Friday is 4, Saturday is 5, Sunday is 6
    if dt.weekday() > 4:
        return False
    market_open = dt.replace(hour=9, minute=15, second=0, microsecond=0)
    market_close = dt.replace(hour=15, minute=45, second=0, microsecond=0)
    return market_open <= dt <= market_close


def format_ist_timestamp(val) -> str:
    """Format any timestamp (string, datetime, or timestamptz) into 'YYYY-MM-DD HH:MM:SS' in IST."""
    if not val:
        return ""
    if isinstance(val, datetime):
        if val.tzinfo is None:
            val = val.replace(tzinfo=timezone.utc)
        return val.astimezone(IST).strftime("%Y-%m-%d %H:%M:%S")
    s = str(val).strip()
    try:
        cleaned = s.replace("Z", "+00:00")
        if "T" not in cleaned and " " in cleaned:
            parts = cleaned.split(" ", 1)
            cleaned = parts[0] + "T" + parts[1]
        dt = datetime.fromisoformat(cleaned)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(IST).strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        pass
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            dt = datetime.strptime(s[:19], fmt).replace(tzinfo=timezone.utc)
            return dt.astimezone(IST).strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            pass
    return s[:19]


def update_all_stock_prices(db) -> dict:
    """Fetch and update prices for all held stocks in parallel, saving aliases and tickers."""
    stocks = get_all_held_stocks(db)
    if not stocks:
        return {"total": 0, "updated": [], "failed": []}

    alias_map = {r["alias"].strip().upper(): r["canonical_name"].strip().upper()
                 for r in db.execute("SELECT alias,canonical_name FROM stock_aliases").fetchall()}
    updated = []
    failed = []
    with ThreadPoolExecutor(max_workers=min(8, len(stocks))) as executor:
        futures = {executor.submit(fetch_stock_quote, stock, alias_map): stock for stock in stocks}
        for future in as_completed(futures):
            stock = futures[future]
            try:
                quote = future.result()
            except Exception:
                logger.warning("A market quote could not be read.")
                quote = None
            if not quote:
                failed.append(stock)
                continue
            for symbol in {stock, quote["ticker"], alias_map.get(stock, stock)}:
                db.execute(
                    """INSERT INTO stock_prices(stock,current_price,previous_close,change,change_pct,updated_at)
                       VALUES (?,?,?,?,?,CURRENT_TIMESTAMP) ON CONFLICT(stock) DO UPDATE SET
                       current_price=excluded.current_price, previous_close=excluded.previous_close,
                       change=excluded.change, change_pct=excluded.change_pct, updated_at=excluded.updated_at""",
                    (symbol, quote["current_price"], quote["previous_close"], quote["change"], quote["change_pct"]),
                )
            updated.append(quote)
    db.commit()
    invalidate_prices_cache()
    return {
        "total": len(stocks),
        "updated": updated,
        "failed": failed,
    }


def get_cached_prices(db) -> dict[str, dict]:
    """Read one price snapshot per application context."""
    if has_app_context() and "stock_prices" in g:
        return g.stock_prices
    result = {}
    for row in db.execute("SELECT * FROM stock_prices").fetchall():
        result[row["stock"].upper()] = {
            "current_price": Decimal(str(row["current_price"])),
            "previous_close": Decimal(str(row["previous_close"])) if row["previous_close"] is not None else None,
            "change": Decimal(str(row["change"] or 0)),
            "change_pct": Decimal(str(row["change_pct"] or 0)),
            "updated_at": format_ist_timestamp(row["updated_at"]),
        }
    if has_app_context():
        g.stock_prices = result
    return result


def get_all_ledger_stocks_summary(db) -> list[dict]:
    """Retrieve all unique stocks present in trades, client holdings, prices, or aliases with complete summary metrics."""
    alias_map = {}
    try:
        alias_rows = db.execute("SELECT alias, canonical_name FROM stock_aliases").fetchall()
        for ar in alias_rows:
            alias_map[ar["alias"].strip().upper()] = ar["canonical_name"].strip().upper()
    except Exception:
        alias_map = {}

    stocks_set = set()
    # 1. Stocks from trades
    try:
        t_rows = db.execute("SELECT DISTINCT stock FROM trades WHERE stock IS NOT NULL AND TRIM(stock) != ''").fetchall()
        for r in t_rows:
            s = (r["stock"] or "").strip().upper()
            if s:
                stocks_set.add(alias_map.get(s, s))
    except Exception:
        pass

    # 2. Stocks from client_shares
    try:
        cs_rows = db.execute("SELECT DISTINCT stock FROM client_shares WHERE stock IS NOT NULL AND TRIM(stock) != ''").fetchall()
        for r in cs_rows:
            s = (r["stock"] or "").strip().upper()
            if s:
                stocks_set.add(alias_map.get(s, s))
    except Exception:
        pass

    # 3. Stocks from stock_prices
    try:
        sp_rows = db.execute("SELECT stock FROM stock_prices WHERE stock IS NOT NULL AND TRIM(stock) != ''").fetchall()
        for r in sp_rows:
            s = (r["stock"] or "").strip().upper()
            if s:
                stocks_set.add(alias_map.get(s, s))
    except Exception:
        pass

    # Cached prices
    cached_prices = get_cached_prices(db)

    # Aggregations from client_shares
    shares_agg = {}
    try:
        agg_rows = db.execute(
            """SELECT stock, client_id, quantity, buy_price FROM client_shares WHERE quantity > 0"""
        ).fetchall()
        for r in agg_rows:
            sym = alias_map.get((r["stock"] or "").strip().upper(), (r["stock"] or "").strip().upper())
            if not sym:
                continue
            if sym not in shares_agg:
                shares_agg[sym] = {"total_qty": Decimal("0"), "clients": set(), "total_cost": Decimal("0")}
            q = Decimal(str(r["quantity"] or 0))
            bp = Decimal(str(r["buy_price"] or 0))
            shares_agg[sym]["total_qty"] += q
            shares_agg[sym]["total_cost"] += q * bp
            shares_agg[sym]["clients"].add(r["client_id"])
    except Exception:
        pass

    # Trade counts
    trades_count_map = {}
    try:
        t_count_rows = db.execute(
            """SELECT stock, COUNT(*) as c FROM trades WHERE stock IS NOT NULL GROUP BY stock"""
        ).fetchall()
        for r in t_count_rows:
            sym = alias_map.get((r["stock"] or "").strip().upper(), (r["stock"] or "").strip().upper())
            trades_count_map[sym] = trades_count_map.get(sym, 0) + r["c"]
    except Exception:
        pass

    result = []
    for sym in sorted(stocks_set):
        quote = cached_prices.get(sym, {})
        agg = shares_agg.get(sym, {"total_qty": Decimal("0"), "clients": set(), "total_cost": Decimal("0")})
        tickers = resolve_ticker_candidates(sym, alias_map)
        ticker = tickers[0] if tickers else sym

        cmp = quote.get("current_price")
        chg = quote.get("change", Decimal("0"))
        chg_pct = quote.get("change_pct", Decimal("0"))
        tot_qty = agg["total_qty"]
        avg_bp = (agg["total_cost"] / agg["total_qty"]).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) if agg["total_qty"] > Decimal("0") else Decimal("0")

        result.append({
            "symbol": sym,
            "ticker": ticker,
            "exchange": "NSE" if not ticker.isdigit() else "BSE",
            "current_price": cmp,
            "change": chg,
            "change_pct": chg_pct,
            "updated_at": quote.get("updated_at"),
            "total_quantity": tot_qty,
            "clients_count": len(agg["clients"]),
            "avg_buy_price": avg_bp,
            "total_cost": agg["total_cost"],
            "trades_count": trades_count_map.get(sym, 0),
        })

    # Sort so stocks with active holdings appear first, then alphabetically
    result.sort(key=lambda s: (-s["total_quantity"], s["symbol"]))
    return result


def _candles_from_result(result) -> list[dict]:
    """Turn one Yahoo chart result into validated daily candles (empty when unusable)."""
    quotes = (result.get("indicators") or {}).get("quote") or []
    if not quotes or not isinstance(quotes[0], dict):
        return []
    bars = quotes[0]
    columns = [result.get("timestamp")] + [bars.get(field) for field in ("open", "high", "low", "close")]
    if any(not isinstance(column, list) for column in columns):
        return []
    volumes = bars.get("volume") or []
    candles = {}
    for i, (ts, op, high, low, close) in enumerate(zip(*columns)):
        if type(ts) is not int or ts <= 0:
            continue
        if any(type(v) not in (float, int) or not 0 < v < 1e12 for v in (op, high, low, close)):
            continue
        if low > min(op, close) or high < max(op, close):
            continue
        volume = volumes[i] if isinstance(volumes, list) and i < len(volumes) else 0
        candles[ts] = {"time": ts, "open": round(op, 2), "high": round(high, 2), "low": round(low, 2),
                       "close": round(close, 2), "volume": volume if type(volume) is int and volume >= 0 else 0}
    return [candles[ts] for ts in sorted(candles)[-2500:]]


@lru_cache(maxsize=64)
def _provider_candles(ticker, range_str, interval, minute):
    # The minute is part of the cache key. Only provider data enters this shared cache.
    result = _chart_result(ticker, range_str, interval)
    if result and ((result.get("meta") or {}).get("symbol") or ticker).upper() != ticker.upper():
        return []
    return _candles_from_result(result) if result else []


INDEX_SYMBOLS = {"^NSEI": "Nifty 50", "^NSEBANK": "Bank Nifty"}


@lru_cache(maxsize=160)
def _tracked_stock_market(symbol: str, minute: int) -> dict:
    result = _chart_result(symbol, "5d", "1d")
    if not result:
        return {}
    meta = result["meta"]
    if (meta.get("symbol") or "").upper() != symbol:
        return {}
    return {
        "candles": _candles_from_result(result),
        "quote": {"price": meta.get("regularMarketPrice"), "time": meta.get("regularMarketTime")},
    }


def fetch_tracked_stock_markets(symbols) -> dict:
    """Load recent trades and closes for exact NSE/BSE instruments."""
    symbols = sorted({s for s in symbols if s and TICKER.fullmatch(s) and s.endswith((".NS", ".BO"))})
    if not symbols:
        return {}
    minute = int(time.monotonic() // 60)
    with ThreadPoolExecutor(max_workers=min(len(symbols), 8)) as pool:
        results = pool.map(lambda symbol: _tracked_stock_market(symbol, minute), symbols)
        return {symbol: data for symbol, data in zip(symbols, results) if data}


def fetch_index_chart(symbol: str, range_str: str = "1y", interval: str = "1d") -> dict:
    """Fetch one allow-listed index. Never accepts a user-supplied symbol."""
    if symbol not in INDEX_SYMBOLS or range_str not in RANGES or interval not in INTERVALS:
        return {"status": "unavailable", "symbol": symbol, "candles": [], "quote": None}
    result = _chart_result(symbol, range_str, interval)
    if result and ((result.get("meta") or {}).get("symbol") or symbol).upper() != symbol.upper():
        result = None
    candles = _candles_from_result(result) if result else []
    meta = (result or {}).get("meta") or {}
    price, ts = meta.get("regularMarketPrice"), meta.get("regularMarketTime")
    quote = ({"price": float(price), "time": int(ts)}
             if type(price) in (int, float) and 0 < price < 1e7 and type(ts) is int and ts > 0 else None)
    return {"status": "ok" if candles else "unavailable", "symbol": symbol, "candles": candles,
            "quote": quote, "source": "Yahoo Finance chart data"}


def fetch_stock_candles(raw_symbol: str, range_str: str = "1mo", interval: str = "1d", db=None) -> dict:
    """Return observed market history, or an explicit empty chart when the feed is unavailable."""
    alias_map = {}
    if db is not None:
        alias_map = {r["alias"].strip().upper(): r["canonical_name"].strip().upper()
                     for r in db.execute("SELECT alias, canonical_name FROM stock_aliases").fetchall()}
    if range_str not in RANGES or interval not in INTERVALS:
        return {"status": "unavailable", "stock": raw_symbol, "candles": []}
    for candidate in resolve_ticker_candidates(raw_symbol, alias_map):
        for ticker in _exchange_symbols(candidate):
            candles = _provider_candles(ticker, range_str, interval, int(time.monotonic() // 60))
            if candles:
                symbol, exchange = ticker.rsplit(".", 1)
                return {"status": "ok", "stock": raw_symbol, "ticker": symbol,
                        "exchange": "BSE" if exchange == "BO" else "NSE", "range": range_str,
                        "interval": interval, "candles": candles, "source": "live"}
    return {"status": "unavailable", "stock": raw_symbol, "range": range_str, "interval": interval, "candles": []}


class DailyPriceScheduler:
    """Background scheduler that updates stock prices every 1 minute during Indian market hours
    (09:15 to 15:45 IST, Mon-Fri) and captures final settlement prices at 15:45 IST."""

    def __init__(self, app):
        self.app = app
        self._thread = None
        self._stop_event = threading.Event()
        self.last_run_time = 0.0

    def start(self):
        if self._thread is not None and self._thread.is_alive():
            return
        self._thread = threading.Thread(target=self._run_loop, daemon=True, name="PriceScheduler")
        self._thread.start()
        logger.info("Stock price scheduler started (20-sec live updates during 09:15-15:45 IST, Mon-Fri).")

    def stop(self):
        self._stop_event.set()

    def _run_loop(self):
        while not self._stop_event.is_set():
            try:
                now_ist = datetime.now(IST)
                now_ts = time.time()
                # Run every 20 seconds if within Indian market hours (09:15 - 15:45 IST, Mon-Fri)
                if is_market_hours(now_ist):
                    if now_ts - self.last_run_time >= 18.0:
                        with self.app.app_context():
                            from .database import get_db
                            res = update_all_stock_prices(get_db())
                            self.last_run_time = now_ts
                            logger.info(
                                "Live 20-sec market price update: %d updated, %d failed at %s IST.",
                                len(res.get("updated", [])),
                                len(res.get("failed", [])),
                                now_ist.strftime("%H:%M:%S"),
                            )
            except Exception as exc:
                logger.error("Error in price scheduler loop: %s", exc)

            # Sleep 5 seconds before checking again
            self._stop_event.wait(5)
