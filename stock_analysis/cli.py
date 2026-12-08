"""Admin-operated CLI for initial research, resume, and publication."""
from __future__ import annotations

import argparse
import json

from stock_analysis.contracts import utc_now_iso
from stock_analysis.graph import run_initial_research
from stock_analysis.persistence import AnalysisStore


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Admin research runner for stock_analysis")
    sub = parser.add_subparsers(dest="cmd", required=True)

    init_p = sub.add_parser("initial", help="Run or resume initial research for an asset")
    init_p.add_argument("--asset-id", required=True)
    init_p.add_argument("--cutoff", default=utc_now_iso()[:10])

    pub_p = sub.add_parser("publish", help="Atomically publish a draft report")
    pub_p.add_argument("--asset-id", required=True)
    pub_p.add_argument("--report-id", required=True)

    from stock_analysis.providers.public_data import (
        NEWS_QUERIES, discover_news, read_mcx_gold_bhavcopy,
    )

    news = sub.add_parser("news", help="Collect recent public news links for initial research")
    news.add_argument("--asset-id", choices=NEWS_QUERIES, required=True)
    news.add_argument("--days", type=int, default=30)
    mcx = sub.add_parser("mcx-bhavcopy", help="Read standard GOLD futures from an MCX UDiFF CSV")
    mcx.add_argument("csv")

    args = parser.parse_args(argv)
    if args.cmd == "news":
        print(json.dumps(discover_news(args.asset_id, days=args.days), indent=2))
        return 0
    if args.cmd == "mcx-bhavcopy":
        with open(args.csv, encoding="utf-8-sig", newline="") as source:
            print(json.dumps(read_mcx_gold_bhavcopy(source), indent=2))
        return 0
    store = AnalysisStore()
    if args.cmd == "initial":
        run = run_initial_research(args.asset_id, args.cutoff, store=store)
        print(json.dumps(run.to_dict(), indent=2))
        return 0
    if args.cmd == "publish":
        store.publish_atomically(args.asset_id, args.report_id, [])
        print(json.dumps({"published": True, "asset_id": args.asset_id, "report_id": args.report_id}))
        return 0
    if args.cmd == "mcx-bhavcopy":
        from stock_analysis.providers.mcx_bhavcopy import parse_mcx_bhavcopy
        print(json.dumps(parse_mcx_bhavcopy(args.csv_file, symbol=args.symbol), indent=2))
        return 0
    if args.cmd == "news":
        from stock_analysis.providers.gdelt import fetch_gdelt_news
        print(json.dumps(fetch_gdelt_news(args.asset_id, days=args.days), indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
