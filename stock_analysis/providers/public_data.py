"""Keyless research inputs. News results are discovery links, not forecasts."""
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from urllib.parse import urlsplit

import httpx

NEWS_QUERIES = {
    "eq_bls_polymers": '"BLS Polymers"',
    "eq_technocraft_ventures": '"Technocraft Ventures"',
    "cmd_mcx_gold": 'gold (bullion OR "central banks" OR "real yields")',
}


def discover_news(asset_id, *, days=7, timeout=8):
    if not 1 <= days <= 90:
        raise ValueError("Choose a news window from 1 to 90 days.")
    response = httpx.get(
        "https://api.gdeltproject.org/api/v2/doc/doc",
        params={"query": NEWS_QUERIES[asset_id], "mode": "artlist",
                "format": "json", "timespan": f"{days}d", "maxrecords": 25},
        timeout=timeout,
    )
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict) or not isinstance(payload.get("articles", []), list):
        raise ValueError("Unexpected GDELT response.")
    articles = payload.get("articles", [])
    results = {}
    for article in articles:
        if not isinstance(article, dict):
            continue
        url = str(article.get("url", ""))
        title = str(article.get("title", "")).strip()
        try:
            parsed = urlsplit(url)
        except ValueError:
            continue
        if parsed.scheme in {"https", "http"} and parsed.hostname and title:
            results[url] = {"url": url, "title": title[:500],
                            "seen_at": str(article.get("seendate", ""))[:20]}
    return list(results.values())


def read_mcx_gold_bhavcopy(source):
    """Extract dated standard GOLD futures closes from an official UDiFF CSV."""
    rows = csv.DictReader(source)
    required = {"TradDt", "Src", "TckrSymb", "FinInstrmTp", "XpryDt", "ClsPric"}
    if not required.issubset(rows.fieldnames or []):
        raise ValueError("Expected an MCX UDiFF Bhavcopy CSV.")
    quotes = []
    for row in rows:
        if row["Src"] != "MCX" or row["TckrSymb"] != "GOLD" or row["FinInstrmTp"] != "COF":
            continue
        session = date.fromisoformat(row["TradDt"])
        expiry = date.fromisoformat(row["XpryDt"])
        try:
            close = Decimal(row["ClsPric"])
        except InvalidOperation as exc:
            raise ValueError("Invalid MCX GOLD close.") from exc
        if session > expiry or not close.is_finite() or close <= 0:
            raise ValueError("Invalid MCX GOLD session, expiry or close.")
        quotes.append({"session": session.isoformat(), "expiry": expiry.isoformat(),
                       "close": str(close), "currency": "INR", "unit": "10 g",
                       "exchange": "MCX", "symbol": "GOLD", "source": "MCX Bhavcopy"})
    if not quotes:
        raise ValueError("The file contains no standard MCX GOLD futures closes.")
    return sorted(quotes, key=lambda quote: (quote["session"], quote["expiry"]))
