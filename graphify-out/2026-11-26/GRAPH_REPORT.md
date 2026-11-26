# Graph Report - Commission  (2026-11-26)

## Corpus Check
- 45 files · ~225,084 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1458 nodes · 3648 edges · 82 communities (39 shown, 43 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 68 edges (avg confidence: 0.56)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `943b9fca`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- sn
- f
- pn
- se
- web.py
- lightweight-charts.js
- trade_parser.py
- ht
- ps
- Es
- Ns
- ds
- ki
- an
- te
- prices.py
- get_db
- u
- bn
- SupabaseStorage
- app.js
- ye
- yi
- apply_sale_fifo
- ks
- create_app
- mi
- j
- .Gn
- at
- .Ab
- .qt
- on
- .St
- .ob
- et
- oi
- c
- N
- .Jp
- .Hs
- .p
- yn
- S
- z
- .Ii
- manifest.json
- vercel.json
- ci
- gn
- ct
- kt
- ti
- clean_phone_number
- Commission Book
- nt
- format_ist
- graphify.md
- graphify.md
- __init__.py
- .br
- .Bn
- .l
- qt
- ei
- di
- .Bn
- SubmissionTests
- .od
- In
- ci
- .Ii
- Alder & Vane redesign brief
- Hi
- format_ist
- .zn
- di

## God Nodes (most connected - your core abstractions)
1. `ki` - 81 edges
2. `an()` - 68 edges
3. `sn()` - 65 edges
4. `f()` - 64 edges
5. `vn` - 57 edges
6. `ds()` - 55 edges
7. `yi()` - 49 edges
8. `create_app()` - 47 edges
9. `get_db()` - 43 edges
10. `ValidationError` - 43 edges

## Surprising Connections (you probably didn't know these)
- `MarketTests` --uses--> `ValidationError`  [INFERRED]
  tests/test_market.py → backend/validation.py
- `TransferTests` --uses--> `ValidationError`  [INFERRED]
  tests/test_transfer.py → backend/validation.py
- `main()` --calls--> `get_db()`  [EXTRACTED]
  update_prices.py → backend/database.py
- `create_app()` --calls--> `parse_text()`  [EXTRACTED]
  backend/web.py → trade_parser.py
- `main()` --calls--> `create_app()`  [EXTRACTED]
  update_prices.py → backend/web.py

## Import Cycles
- None detected.

## Communities (82 total, 43 thin omitted)

### Community 2 - "pn"
Cohesion: 0.05
Nodes (7): d(), et, lt(), pn, un(), we, ys()

### Community 3 - "se"
Cohesion: 0.06
Nodes (28): ge(), O(), se(), xe, addRow(), authorization(), checkRow(), commitSubmission() (+20 more)

### Community 5 - "web.py"
Cohesion: 0.20
Nodes (14): Vercel's WSGI entrypoint; all state lives in PostgreSQL and private Storage., configure_app(), credential_version(), csrf_token(), has_cron_credential(), local_setup_allowed(), _request_is_loopback(), require_csrf() (+6 more)

### Community 6 - "lightweight-charts.js"
Cohesion: 0.08
Nodes (9): ae(), bt(), ei, jt, le(), mt(), oe(), pt() (+1 more)

### Community 7 - "trade_parser.py"
Cohesion: 0.11
Nodes (43): _anchors(), _bad_status(), _card_blocks(), _date_info(), detect_platform(), _execution_text(), extract_orders(), _extract_records() (+35 more)

### Community 9 - "ps"
Cohesion: 0.13
Nodes (12): drawEarnings(), monthLabel(), svgElement(), bs(), gs(), hs(), ms(), ps (+4 more)

### Community 16 - "prices.py"
Cohesion: 0.10
Nodes (27): _chart_result(), DailyPriceScheduler, _exchange_symbols(), fetch_stock_candles(), fetch_stock_quote(), format_ist_timestamp(), get_all_held_stocks(), get_all_ledger_stocks_summary() (+19 more)

### Community 17 - "get_db"
Cohesion: 0.19
Nodes (8): close_db(), complete_request(), Database, init_local(), install_database(), _params(), Result, _row()

### Community 18 - "u"
Cohesion: 0.14
Nodes (4): ft(), gt, tt, y()

### Community 19 - "bn"
Cohesion: 0.08
Nodes (5): bn, gn, ji, qi(), T()

### Community 20 - "SupabaseStorage"
Cohesion: 0.20
Nodes (10): get_storage(), LocalStorage, safe_path(), StorageUnavailable, SupabaseStorage, validate_image(), migrate_local(), ValidationError (+2 more)

### Community 21 - "app.js"
Cohesion: 0.15
Nodes (15): applyLiveQuoteUpdates(), cleanPhoneNumberValue(), initPhoneInputs(), initPrivacy(), initStockAutocomplete(), isMarketOpenIST(), loadStockSuggestions(), pollLiveQuotes() (+7 more)

### Community 24 - "apply_sale_fifo"
Cohesion: 0.06
Nodes (65): get_db(), admin_credentials(), aggregate_clients_sql(), apply_sale_fifo(), authorize_upload(), dec(), decode_receipt(), effective_rule() (+57 more)

### Community 25 - "ks"
Cohesion: 0.21
Nodes (4): gi(), he(), Vt(), wn()

### Community 26 - "create_app"
Cohesion: 0.21
Nodes (14): inspect_local(), Explicit, preflighted migration from a read-only SQLite source to an empty cloud, client_name(), identifier(), number(), rule_values(), text(), trade_values() (+6 more)

### Community 27 - "mi"
Cohesion: 0.12
Nodes (7): bi(), fi(), mi, pi(), ui(), vi(), wi()

### Community 28 - "j"
Cohesion: 0.14
Nodes (3): j, qt, xi

### Community 33 - "on"
Cohesion: 0.07
Nodes (4): q(), ri, zi, Zs()

### Community 45 - "S"
Cohesion: 0.20
Nodes (8): _decode_key(), push_endpoint(), PushSession, Validate browser subscriptions before storage and again before delivery., send_notifications(), subscription_info(), Session, MarketTests

### Community 46 - "z"
Cohesion: 0.27
Nodes (4): hn(), ln(), rn(), tn()

### Community 48 - "manifest.json"
Cohesion: 0.25
Nodes (7): background_color, display, icons, name, short_name, start_url, theme_color

### Community 49 - "vercel.json"
Cohesion: 0.29
Nodes (6): bom1, builds, crons, regions, routes, version

### Community 51 - "ci"
Cohesion: 0.25
Nodes (3): kn, qn(), R()

### Community 52 - "gn"
Cohesion: 0.10
Nodes (7): dt, G(), ki, ni, vs(), xn(), _()

### Community 54 - "ct"
Cohesion: 0.17
Nodes (11): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Alder & Vane — Project Summary, Commission Rules (+3 more)

### Community 56 - "ti"
Cohesion: 0.14
Nodes (5): as(), ls(), on, ut, wt()

### Community 58 - "Commission Book"
Cohesion: 0.33
Nodes (5): Alder & Vane, Features, How screenshot reading works (no AI API calls), Production upgrade, Run

### Community 65 - ".br"
Cohesion: 0.18
Nodes (3): Cn, I, xs()

### Community 66 - ".Bn"
Cohesion: 0.17
Nodes (3): be(), Ce(), It

### Community 67 - ".l"
Cohesion: 0.18
Nodes (3): cs(), fs(), Ts()

### Community 69 - "ei"
Cohesion: 0.22
Nodes (5): E, ee(), H, re(), ue()

### Community 71 - ".Bn"
Cohesion: 0.14
Nodes (4): st, u(), X(), z()

### Community 77 - "Alder & Vane redesign brief"
Cohesion: 0.20
Nodes (9): Aldervain redesign roadmap, Change the production link, Design decisions, Design references, Implementation reviewed, Original design specification, Prompt for the release model, What existing PWA users should expect (+1 more)

### Community 79 - "format_ist"
Cohesion: 0.50
Nodes (4): format_ist(), parse_utc_datetime(), Parse any datetime, string, or timestamp into a timezone-aware UTC datetime., Format UTC timestamp to IST in various formats:     - chip: '09:20 AM' if today,

## Knowledge Gaps
- **35 isolated node(s):** `name`, `short_name`, `start_url`, `display`, `background_color` (+30 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **43 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `sn()` connect `sn` to `.qt`, `.St`, `pn`, `zi`, `oi`, `lightweight-charts.js`, `et`, `.l`, `z`, `.od`, `.Fc`, `ks`, `.Gn`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Why does `an()` connect `an` to `.qt`, `pn`, `.l`, `qt`, `zi`, `lightweight-charts.js`, `.Oc`, `.od`, `Es`, `Ns`, `ds`, `ki`, `.Jp`, `z`, `bn`, `ci`, `.Gn`, `at`?**
  _High betweenness centrality (0.043) - this node is a cross-community bridge._
- **Why does `se()` connect `se` to `ks`, `ei`, `lightweight-charts.js`, `on`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **What connects `name`, `short_name`, `start_url` to the rest of the system?**
  _35 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sn` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._
- **Should `pn` be split into smaller, more focused modules?**
  _Cohesion score 0.05267778753292362 - nodes in this community are weakly interconnected._
- **Should `se` be split into smaller, more focused modules?**
  _Cohesion score 0.060496067755595885 - nodes in this community are weakly interconnected._