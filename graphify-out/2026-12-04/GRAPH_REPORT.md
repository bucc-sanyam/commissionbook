# Graph Report - Commission  (2026-12-04)

## Corpus Check
- 46 files · ~224,622 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1458 nodes · 3650 edges · 78 communities (38 shown, 40 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 68 edges (avg confidence: 0.56)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a8991d31`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- sn
- f
- pn
- se
- zi
- web.py
- lightweight-charts.js
- trade_parser.py
- ht
- ps
- Es
- Ns
- ds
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
- et
- oi
- c
- .Oc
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
- .od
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
- SubmissionTests
- In
- ci
- .Ii
- Alder & Vane redesign brief
- Hi

## God Nodes (most connected - your core abstractions)
1. `ki` - 81 edges
2. `an()` - 68 edges
3. `sn()` - 65 edges
4. `f()` - 64 edges
5. `vn` - 57 edges
6. `ds()` - 55 edges
7. `yi()` - 49 edges
8. `create_app()` - 47 edges
9. `ValidationError` - 43 edges
10. `get_db()` - 42 edges

## Surprising Connections (you probably didn't know these)
- `MarketTests` --uses--> `ValidationError`  [INFERRED]
  tests/test_market.py → backend/validation.py
- `main()` --calls--> `get_db()`  [EXTRACTED]
  update_prices.py → backend/database.py
- `TransferTests` --uses--> `ValidationError`  [INFERRED]
  tests/test_transfer.py → backend/validation.py
- `create_app()` --calls--> `parse_text()`  [EXTRACTED]
  backend/web.py → trade_parser.py
- `main()` --calls--> `create_app()`  [EXTRACTED]
  update_prices.py → backend/web.py

## Import Cycles
- None detected.

## Communities (78 total, 40 thin omitted)

### Community 2 - "pn"
Cohesion: 0.06
Nodes (8): d(), lt(), on, pn, un(), we, wt(), ys()

### Community 3 - "se"
Cohesion: 0.17
Nodes (24): addRow(), authorization(), checkRow(), commitSubmission(), csrfToken(), extractTrades(), goToStep(), handleFiles() (+16 more)

### Community 5 - "web.py"
Cohesion: 0.22
Nodes (13): Vercel's WSGI entrypoint; all state lives in PostgreSQL and private Storage., configure_app(), credential_version(), csrf_token(), has_cron_credential(), local_setup_allowed(), _request_is_loopback(), require_csrf() (+5 more)

### Community 6 - "lightweight-charts.js"
Cohesion: 0.07
Nodes (8): bt(), di(), ei, jt, mt(), pt(), v(), X()

### Community 7 - "trade_parser.py"
Cohesion: 0.09
Nodes (44): SubmissionTests, _anchors(), _bad_status(), _card_blocks(), _date_info(), detect_platform(), _execution_text(), extract_orders() (+36 more)

### Community 8 - "ht"
Cohesion: 0.11
Nodes (3): A(), ht, st

### Community 9 - "ps"
Cohesion: 0.07
Nodes (14): drawEarnings(), monthLabel(), svgElement(), bs(), gs(), hs(), ms(), ps (+6 more)

### Community 12 - "ds"
Cohesion: 0.09
Nodes (4): cs(), ds(), Ts(), xs()

### Community 16 - "prices.py"
Cohesion: 0.10
Nodes (27): _chart_result(), DailyPriceScheduler, _exchange_symbols(), fetch_stock_candles(), fetch_stock_quote(), format_ist_timestamp(), get_all_held_stocks(), get_all_ledger_stocks_summary() (+19 more)

### Community 17 - "get_db"
Cohesion: 0.12
Nodes (13): close_db(), complete_request(), Database, init_local(), install_database(), _params(), Result, _row() (+5 more)

### Community 18 - "u"
Cohesion: 0.12
Nodes (4): ni, tt, u(), _()

### Community 20 - "SupabaseStorage"
Cohesion: 0.22
Nodes (6): get_storage(), LocalStorage, safe_path(), StorageUnavailable, SupabaseStorage, validate_image()

### Community 21 - "app.js"
Cohesion: 0.15
Nodes (15): applyLiveQuoteUpdates(), cleanPhoneNumberValue(), initPhoneInputs(), initPrivacy(), initStockAutocomplete(), isMarketOpenIST(), loadStockSuggestions(), pollLiveQuotes() (+7 more)

### Community 24 - "apply_sale_fifo"
Cohesion: 0.06
Nodes (64): get_db(), admin_credentials(), apply_sale_fifo(), authorize_upload(), dec(), decode_receipt(), effective_rule(), enrich() (+56 more)

### Community 26 - "create_app"
Cohesion: 0.25
Nodes (17): inspect_local(), migrate_local(), Explicit, preflighted migration from a read-only SQLite source to an empty cloud, client_name(), identifier(), number(), rule_values(), submission_uuid() (+9 more)

### Community 27 - "mi"
Cohesion: 0.18
Nodes (6): bi(), fi(), pi(), ui(), vi(), wi()

### Community 28 - "j"
Cohesion: 0.14
Nodes (3): j, qt, xi

### Community 30 - "at"
Cohesion: 0.06
Nodes (9): at, Fn, In, kn, Pe(), qn(), R(), xn() (+1 more)

### Community 41 - ".Jp"
Cohesion: 0.20
Nodes (3): b(), k, S()

### Community 43 - ".p"
Cohesion: 0.11
Nodes (3): ge(), O(), se()

### Community 45 - "S"
Cohesion: 0.20
Nodes (8): _decode_key(), push_endpoint(), PushSession, Validate browser subscriptions before storage and again before delivery., send_notifications(), subscription_info(), Session, MarketTests

### Community 46 - "z"
Cohesion: 0.24
Nodes (4): hn(), ln(), rn(), tn()

### Community 48 - "manifest.json"
Cohesion: 0.25
Nodes (7): background_color, display, icons, name, short_name, start_url, theme_color

### Community 49 - "vercel.json"
Cohesion: 0.29
Nodes (6): bom1, builds, crons, regions, routes, version

### Community 52 - "gn"
Cohesion: 0.12
Nodes (5): dt, G(), Hi(), ki, vs()

### Community 54 - "ct"
Cohesion: 0.17
Nodes (11): 1. Project Overview, 2. Technology Stack, 3. Directory Structure & Key Files, 4. Financial & Business Logic, 5. Security & Authentication, 6. Development & Deployment Guidelines, Alder & Vane — Project Summary, Commission Rules (+3 more)

### Community 57 - "clean_phone_number"
Cohesion: 0.22
Nodes (3): ai(), li(), oi

### Community 58 - "Commission Book"
Cohesion: 0.33
Nodes (5): Alder & Vane, Features, How screenshot reading works (no AI API calls), Production upgrade, Run

### Community 66 - ".Bn"
Cohesion: 0.09
Nodes (6): be(), ft(), gt, It, ls(), ut

### Community 67 - ".l"
Cohesion: 0.14
Nodes (4): fs(), I, ii, z()

### Community 69 - "ei"
Cohesion: 0.16
Nodes (8): ae(), E, ee(), H, le(), oe(), re(), ue()

### Community 75 - "ci"
Cohesion: 0.13
Nodes (4): ci(), gi(), he(), mi

### Community 77 - "Alder & Vane redesign brief"
Cohesion: 0.20
Nodes (9): Aldervain redesign roadmap, Change the production link, Design decisions, Design references, Implementation reviewed, Original design specification, Prompt for the release model, What existing PWA users should expect (+1 more)

## Knowledge Gaps
- **35 isolated node(s):** `name`, `short_name`, `start_url`, `display`, `background_color` (+30 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **40 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `vn` connect `f` to `.St`, `pn`, `c`, `lightweight-charts.js`, `ki`, `an`, `z`, `bn`?**
  _High betweenness centrality (0.043) - this node is a cross-community bridge._
- **Why does `sn()` connect `sn` to `.St`, `zi`, `oi`, `lightweight-charts.js`, `.Bn`, `et`, `.Oc`, `z`, `an`, `.Fc`, `ks`, `.Gn`, `.Ab`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Why does `ki` connect `gn` to `f`, `pn`, `zi`, `lightweight-charts.js`, `ht`, `ps`, `Ns`, `ds`, `an`, `te`, `u`, `bn`, `yi`, `mi`, `j`, `.Gn`, `at`, `.Ab`, `.qt`, `on`, `c`, `.Oc`, `N`, `.Jp`, `.p`, `yn`, `z`, `ci`, `kt`, `ti`, `.l`, `qt`, `ei`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **What connects `name`, `short_name`, `start_url` to the rest of the system?**
  _35 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sn` be split into smaller, more focused modules?**
  _Cohesion score 0.14461538461538462 - nodes in this community are weakly interconnected._
- **Should `pn` be split into smaller, more focused modules?**
  _Cohesion score 0.05698778833107191 - nodes in this community are weakly interconnected._
- **Should `lightweight-charts.js` be split into smaller, more focused modules?**
  _Cohesion score 0.0735632183908046 - nodes in this community are weakly interconnected._