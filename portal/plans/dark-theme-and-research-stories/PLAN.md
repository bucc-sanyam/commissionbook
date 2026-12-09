# Dark theme rebuild, research stories and site upgrades

Implementation handoff prepared on 8 December 2026 for the implementing model. Owner: Siam.

This folder contains everything needed to implement the work without further questions:

| File | Contents |
| --- | --- |
| `PLAN.md` (this file) | Decisions, findings, designs, phase-by-phase steps, acceptance criteria, backlog |
| `APPENDIX_A_DARK_THEME.md` | Colour codemod, dark stylesheet, theme controller, chart patch, template diffs |
| `APPENDIX_B_RESEARCH_STORIES.md` | Calculation modules, story content, backend, templates, CSS, JavaScript, tests |
| `APPENDIX_C_QA.md` | Sample-data seeding, dark-mode audit, light-mode equivalence check, manual checklist |

Every code listing in the appendices was implemented and run in a full copy of this repository before this plan was written. Following the phases below reproduces that verified state byte for byte. In that copy, the portal suite passed 47 of 47 tests, the `stock_analysis` suite passed 23 of 23, and the dark-mode audit reported zero contrast failures across 60 page and viewport combinations. The light-mode comparison found no colour differences apart from a pulsing animation captured mid-frame.

---

## 0. Read this first

### 0.1 What you are building

1. **A rebuilt dark theme** for every admin, client and public page, including phones and the installed app (PWA). **Light mode must look exactly as it does today.**
2. **Research stories**: the Analysis page reimagined as a chaptered story that walks a reader through the business, its numbers, its price chart and both sides of the argument. It covers BLS Polymers, Technocraft Ventures and MCX GOLD, plus a story library and access for clients behind a switch.
3. **Footer clean-up**: the "Why Alder & Vane?" note appears only on the home pages (admin Overview, the client Overview tab) and the sign-in page keeps its existing story panel.

### 0.2 Golden rules

1. **Do not change light mode.** Every colour change uses the pattern `var(--dk-<token>, <original light colour>)`. `--dk-*` tokens exist only under `[data-theme="dark"]`, so light mode always falls back to the original colour. The light-equivalence check in Appendix C must pass after Phase 1 and Phase 2.
2. **All dark-mode rules live in `portal/static/theme-dark.css`**, and every selector there starts with `[data-theme="dark"]`, apart from its `@media print` reset. A test enforces this.
3. **Never write a raw colour in a template `style=""` attribute again.** Use a class, an existing token or the `var(--dk-…, #light)` pattern. A test enforces this for templates.
4. **Page views must make zero market-data or research-provider calls.** Price history for stories is stored by the daily job or an admin's "Refresh market data" button and read from the database.
5. **Never present invented numbers.** Story sentences come from cited sources, from the reviewed annual figures, or from deterministic calculations on stored prices. Development scenario numbers stay admin-only and labelled.
6. **Content Security Policy:** scripts load from `/static` or carry `nonce="{{ g.csp_nonce }}"`. Inline event handlers such as `onclick=` are blocked. Browser `fetch` may only call this site.
7. **Keep Flask, Jinja and vanilla JavaScript.** Add no dependencies to `requirements*.txt`. Playwright is a local QA tool only.
8. **Restart the Flask server after editing templates or Python.** With debug off, Jinja caches compiled templates and you will otherwise test stale pages.
9. **In `tojson` payloads, read optional story keys with `story.get('key')`.** A missing key becomes Jinja `Undefined`, which cannot be serialised and causes a 500 error.
10. **Do not edit the root `templates/` folder.** It is a stale, unused copy. The app renders `portal/templates/`.
11. **Do not commit or push unless the owner asks.** The repository's post-commit hook may push to `main` and `master`, which deploy to production.
12. Follow the phases in order. Finish each phase's **Verify** step before starting the next.

### 0.3 Environment and commands (run from the repository root)

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt     # Python 3.10+ (repo pins 3.14)
.venv/bin/python app.py                                                # http://127.0.0.1:5050
.venv/bin/python -m unittest discover -s portal/tests                  # portal suite
.venv/bin/python -m unittest discover -s stock_analysis/tests          # analysis suite
graphify update .                                                      # after portal/cross-module changes
```

Useful environment variables for local runs:

| Variable | Purpose |
| --- | --- |
| `COMMISSION_DB=/tmp/av-qa/qa.db` | Point the app at a **copy** of the database. Never seed the real `commission.db`. |
| `COMMISSION_UPLOAD_DIR=/tmp/av-qa/uploads` | Keep uploads out of the repository |
| `ADMIN_PASSWORD=AdminPass12345` | Local-only admin password (10+ characters) for testing |
| `AWS_LAMBDA_FUNCTION_NAME=off` | Disables the background price scheduler so numbers stay still during comparisons |
| `PORT=5077` | Choose a port |
| `PYTHONDONTWRITEBYTECODE=1` | Avoid `__pycache__` files in the tree |

### 0.4 Definition of done

- [ ] Phases 0–7 complete, and every phase's Verify step passed.
- [ ] `portal/tests` and `stock_analysis/tests` pass (expect 47 and 23 tests).
- [ ] `qa_dark_audit.py` exits 0 ("0 contrast failures, 0 unexpected light surfaces").
- [ ] `qa_light_equivalence.py` shows `TOTAL DIFFS 0` or only `.ticker-pulse` lines.
- [ ] Manual checklist in Appendix C §C5 completed on a phone-sized viewport in both themes.
- [ ] `portal/PROJECT_SUMMARY.md`, `REPO_STRUCTURE.txt` and `TO-DO-BY-SIAM.md` updated, and `graphify update .` run.

---

## 1. Owner decisions (defaults already applied in this plan)

The owner can change a default before work starts. Change only the noted files.

| # | Decision | Default in this plan | Alternative and what changes |
| --- | --- | --- | --- |
| D1 | Dark palette | "Aubergine Night": the approved preview palette (`#211e22` canvas, `#2c272d` surfaces, `#deb4d1` accent) with stronger input borders and a calmer button fill | Other values: edit only the tokens at the top of `theme-dark.css` |
| D2 | Primary buttons in dark mode | Mid-tone plum fill `#c995bb` with dark text (6.7:1). The paler `#deb4d1` produced glare on full-width phone buttons. | Use `#deb4d1`: change `--dk-accent-fill` |
| D3 | "Why Alder & Vane?" note | Admin Overview, client Overview tab only. The sign-in page keeps its existing story panel. | Show it on sign-in too: add `{{ brand_story() }}` under `.auth-story-main` in `login.html` |
| D4 | Research stories for clients | Available behind **Settings → Research stories**, **off** by default | Always on: set the setting to `on` after release |
| D5 | Development (fixture) scenario numbers | Admin-only collapsible ("Sample scenario model"). Clients see qualitative scenarios. | Show to clients only after a validated model replaces fixtures |
| D6 | Gold price chart | Uses Nippon India ETF Gold BeES (`GOLDBEES.NS`) as a **labelled proxy** until licensed MCX data exists | Hide the chart chapter for gold: remove the `chart` chapter from the gold story |
| D7 | Light-theme accessibility issues found by the audit | **Not fixed** (light mode is frozen). Listed in the backlog. | Approve backlog items B1–B5 individually |
| D8 | Mobile drawer shadow bug and broken sticky portal top bar (both themes) | **Not fixed by default** because they change light mode. Backlog B1–B2. | Approve to fix |
| D9 | iOS installed app status bar | Server renders `black` style when the saved theme is dark, applied at the next app launch | Keep `default` everywhere: remove the conditional in `base.html` |
| D10 | Market data refresh for stories | Daily scheduled job, existing `/analysis/api/daily-update`, plus an admin "Refresh market data" button | — |

---

## 2. What the audit found

The audit seeded a copy of the database with four clients and sixteen trades. It visited **30 page types** (20 admin pages, 6 client portal tabs, sign-in, admin sign-in, the submission link and the payment link) in **both themes** at **1440 px and 390 px**, for 120 audits, and walked all three steps of the client submission wizard in dark mode. Each audit recorded contrast failures (WCAG 2.2: 4.5:1, or 3:1 for large text), light-coloured surfaces in dark mode ("light islands"), horizontal overflow, tap targets and console errors. It also took screenshots of every page plus drawers, dialogs and the client pop-up alert.

### 2.1 Dark theme: why it looks broken

| Page (dark) | Contrast failures, desktop / phone | Light islands, desktop / phone |
| --- | --- | --- |
| Trade ledger | 33 / 203 | 7 / 12 |
| Client portal Overview | 65 / 112 | 10 / 16 |
| Client portal Advisory & Charges | 64 / 84 | 9 / 15 |
| Overview (dashboard) | 19 / 65 | 12 / 14 |
| Holdings | 14 / 62 | 13 / 15 |
| Clients | 5 / 25 | 16 / 16 |
| Client detail | 12 / 34 | 13 / 13 |
| Charts | 23 / 23 | 12 / 12 |
| **After this plan (all 60 dark audits)** | **0** | **0** (only intended accent fills remain) |

Root causes:

1. **Hard-coded colours everywhere.** There are 611 distinct colour literals and 1,410 occurrences in templates and stylesheets, with about 1,050 inline `style=""` attributes (`portal.html` has 328 and `client_detail.html` 307). Most come from an older green Material/Tailwind palette (`#1b5e20`, `#e8f5e9`, `#991b1b`, `#fecaca`…). Dark-mode variables cannot reach these values.
2. **The accent was never remapped.** The previous dark block redefined some variables but left `--green` and `--green-dark` (the aubergine accent used by buttons, links, active tabs and section headings) unchanged. The result was aubergine text on a near-black background, including the sign-in tab label and the "Commission slab" headings, and muddy primary buttons.
3. **Phone card lists are white.** Trades, holdings, clients and alerts use white cards with pastel dark-mode text on top, which are unreadable.
4. **Charts keep light colours.** Candles, volume bars, target lines and OHLC legend text (`#222`) were fixed in script. A theme switch recoloured only the chart background.
5. **No platform integration.** There was no System option, no live tracking of the device setting, a fixed `theme-color` and a fixed iOS status bar style.

### 2.2 Light theme (kept as is)

The light theme is coherent and polished. The audit also found these light-mode issues, which this plan does **not** fix (see D7 and the backlog):

- Small grey-green text in the charge breakdown (`#9eb09e` at 2.1:1) and sage labels such as `.mtd-label` (3.6–3.9:1).
- Text at 8–9 px in sidebar labels and tags.
- Undersized phone tap targets: trade-card checkboxes (14 px), info buttons (16 px) and chart scale buttons (21 px).
- The closed phone drawer's shadow bleeds onto the left edge of the portal.
- The portal's sticky top bar never sticks, because `html, body, .app-shell { overflow-x: hidden }` disables `position: sticky`.

### 2.3 Analysis page: why it feels disconnected

- The chart plots **11 fixture prices** with three dotted "example end values" on a separate time scale. It looks thin and explains little.
- `detail.html` shows editorial research **or** the report sections, never both. All three assets have research, so technical analysis and evidence never appear.
- Annual figures appear as a plain table with no visual and no reading of what changed.
- Sections ("Understanding the business", "Historical fundamentals", "Drivers", "Recent developments", "How to read the signals"…) stand alone. Nothing links an event to a number or a chapter to the next.
- No technical analysis uses real prices. Real end-of-day history is available through the app's existing Yahoo integration: **BLS Polymers 24 sessions** (first session 3 Nov 2026), **Technocraft Ventures 78 sessions** (14 Aug 2026), **GOLDBEES 246 sessions**.
- The glossary defines calculators and `/analysis/api/learning/calculate` exists, but the page never uses them.
- Clients are blocked (403), and the client portal has no entry point.

### 2.4 Footer

`base.html` renders `brand_story()` in the footer of **every** admin page. `portal.html` renders it under **every** client tab.

### 2.5 Phones and the installed app

- No page scrolls horizontally on a 390 px phone. The only elements outside the viewport are the closed drawers, as intended.
- The dark-mode failures above are worst on phones, because the phone card lists are white.
- Long full-page screenshots repeat the page header after about 8,000 CSS pixels. That is a Chrome capture limit (16,384 device pixels), **not** a layout bug.

---

## 3. Dark theme design: "Aubergine Night"

### 3.1 Principles

- Same brand and same hierarchy as light mode: a warm aubergine-tinted charcoal, never pure black.
- Depth comes from **lighter surfaces and hairline borders**, not shadows. Only dialogs and popovers use a deep shadow.
- Pastel status colours (green, red, gold, blue) on dark tints. Text on a pastel **fill** is always dark.
- Every text colour meets AA on every surface it can appear on. Input borders meet 3:1.

### 3.2 Token reference (defined only under `[data-theme="dark"]`)

| Token | Value | Use | Contrast notes |
| --- | --- | --- | --- |
| `--dk-bg` | `#211e22` | Page canvas, top bar base | — |
| `--dk-surface` | `#2c272d` | Cards on phones, dialogs, popovers, white surfaces | — |
| `--dk-surface-2` | `#342e35` | Inset or tinted panels (formerly very light tints) | — |
| `--dk-surface-3` | `#3d363e` | Chips, hovered or selected items, mid-grey fills | — |
| `--dk-sunken` | `#1c191d` | Input fields | — |
| `--dk-ink` | `#eee7ed` | Primary text | 13.6:1 on bg, 9.6:1 on surface-3 |
| `--dk-ink-2` | `#d9d0d8` | Strong secondary text | 11.0:1 on bg |
| `--dk-muted` | `#bbb0bc` | Secondary text | 7.9:1 on bg, 5.6:1 on surface-3 |
| `--dk-faint` | `#a196a2` | Tertiary text (not on surface-3) | 5.8:1 on bg, 4.7:1 on surface-2 |
| `--dk-line-soft` / `--dk-line` | `#3a333b` / `#4b424d` | Dividers (decorative) | — |
| `--dk-line-strong` | `#7d717f` | Input borders, strong outlines | 3.8:1 on sunken, 3.2:1 on surface |
| `--dk-accent` | `#deb4d1` | Links, active text, accent lines | 9.1:1 on bg |
| `--dk-accent-strong` | `#ecc9e2` | Link hover | — |
| `--dk-accent-fill` / `-hover` | `#c995bb` / `#d6a9c9` | Primary button fill | Dark text 6.7:1 |
| `--dk-accent-soft` / `--dk-accent-line` | `#3b2e39` / `#6b4f64` | Active nav background, accent borders | — |
| `--dk-on-accent` | `#211e22` | Text on accent fills | — |
| `--dk-pos` / `-soft` / `-line` / `--dk-on-pos` | `#9cd6bc` / `#1e3128` / `#345c4a` / `#0f2219` | Gains, success | Text 10.0:1 on bg, on-fill 10.1:1 |
| `--dk-neg` / … | `#f3b2a6` / `#3a2427` / `#6e3f41` / `#2b1313` | Losses, errors | 9.2:1 / 9.7:1 |
| `--dk-warn` / … | `#dec17f` / `#362d1c` / `#6b5528` / `#241b08` | Amber, pending | 9.5:1 / 9.8:1 |
| `--dk-info` / … | `#9ccbf0` / `#1c2934` / `#2f4c66` / `#0c1a25` | Information | 9.6:1 / 10.3:1 |
| `--dk-overlay` / `--dk-backdrop` | `rgba(44,39,45,.92)` / `rgba(10,8,11,.66)` | Loading overlays / dialog backdrops | — |
| `--dk-chart-*` | bg `#211e22`, grid `#302a31`, text `#bbb0bc`, crosshair `#6a5f6c`, up `#5fbf94`, down `#e8806f`, volume at 32% alpha | Lightweight Charts | Candles 7.4:1 and 6.1:1 on bg |

Dark mode also remaps the legacy light variables (`--bg`, `--card`, `--ink`, `--muted`, `--line`, **`--green`, `--green-dark`**, `--mint`, `--lime`, `--positive`, `--negative`, `--amber`, `--sidebar`…) to these tokens, so CSS that already uses variables follows automatically.

### 3.3 How the colour bridge works

A light colour that is safe to keep in light mode is wrapped once:

```html
<!-- before -->
<span style="background:#e8f5e9;color:#1b5e20;border:1px solid #c8e6c9">Active</span>
<!-- after (light mode renders exactly the same colours) -->
<span style="background:var(--dk-pos-soft, #e8f5e9);color:var(--dk-pos, #1b5e20);border:1px solid var(--dk-pos-line, #c8e6c9)">Active</span>
```

The codemod (Appendix A §A1) chooses the token from the **property** (text, surface or line), the **hue family** (neutral, plum, green, red, amber, gold or blue) and the **lightness**. White text on a saturated fill becomes `var(--dk-on-<family>, #fff)`. It handles Jinja ternaries inside `style=""`, skips always-dark surfaces (sidebars, sign-in hero, scrims) and `<script>` blocks, and is idempotent. The chart patch (§A5) and the dark stylesheet handle the 64 script colours, 15 alpha colours and 12 translucent tints it reports.

### 3.4 Component treatments

| Component | Dark treatment |
| --- | --- |
| Admin and portal sidebars | `#19161a` with a soft right border. The active item has an accent-soft background, light text and a 3 px accent bar on the left. |
| Top bars | `rgba(33,30,34,.88)` with a 12 px backdrop blur and a soft bottom line |
| Desktop cards (`.card`) | Transparent: the "ruled, unboxed" look from light mode is kept |
| Phone list cards and boxed panels | `--dk-surface` with `--dk-line` borders (converted from `#fff`) |
| Primary button | Accent fill `#c995bb` with dark text. Hover `#d6a9c9`. No shadow. |
| Secondary, ghost and icon buttons | Surface with line border. Hover uses surface-2 and ink text. |
| Danger button | Red soft background, red line, red text |
| Native buttons with no background of their own (submission wizard step pills) | `surface-2`, so the browser's dark default grey (`#6b6b6b`, which gave 2.6:1) never appears |
| Inputs, selects and textareas | Sunken background, `#7d717f` border (3:1), accent focus ring, faint placeholder, `color-scheme: dark` for native pickers |
| Tables | Muted transparent header, soft row lines, surface on hover, accent-soft when selected |
| Badges, pills and status | Status soft background with pastel status text. Neutral badges use surface-3. |
| Banners (mismatch audit, warnings) | Red or amber soft background with matching line and pastel heading |
| Dialogs and popovers | Surface, line border, deep shadow, dark backdrop |
| Toasts | Existing dark fills plus a strong border and shadow so they separate from the page |
| Brand tile behind the tree mark | Stays `#542d49` (brand constant) |
| Focus and selection | Accent focus outline. Selection uses accent-line with white text. |
| Privacy blur | Unchanged |

### 3.5 Charts

- **Dashboard bars and donut** already read CSS variables and redraw on `themechange`. No change is needed.
- **Candlestick charts (admin Charts and portal Stock Charts):** `window.chartPalette()` and `window.chartThemeOptions()` in `theme.js` return today's light colours in light mode and the dark tokens in dark mode. On `themechange` the page re-applies the layout, recolours candles, re-sets volume bar colours from the loaded candles and recolours target price lines. The OHLC legend uses `palette.legendValue`.
- **Story charts** read CSS variables and fully redraw on `themechange`.

### 3.6 Phones and the installed app

- `theme.js` keeps a single `<meta name="theme-color">` in sync: `#29232b` in light mode (unchanged) and `#211e22` in dark mode. Android's address bar and the installed app's title bar follow immediately.
- `theme.js` writes cookie `av_theme=light|dark|system`. `base.html` uses it to render `data-theme="dark"`, the dark `theme-color` and `apple-mobile-web-app-status-bar-style="black"` on the server. **iOS reads the status-bar style when the installed app launches**, so a change applies from the next launch.
- The **System** choice follows the device setting live, including the automatic switch at sunset.
- `manifest.json` is unchanged. The launch splash stays ivory, a known and accepted limitation, because the manifest cannot vary by theme.
- On story pages only, `overflow-x: clip` replaces `hidden` on `html`, `body` and `.app-shell` so the sticky chapter bar works (fallback where `:has()` is unsupported: the bar simply scrolls away).
- On phones the story's lesson dialog becomes a bottom sheet.

### 3.7 Rules for all future code

- New components use variables (`--ink`, `--muted`, `--line`, `--card`, `--bg`) or `var(--dk-…, #light)`.
- Canvas and chart libraries cannot read `var()`. Call `window.themeColor(name, lightFallback)` or `window.chartPalette()` and redraw on `themechange`.
- Add dark-only adjustments to `theme-dark.css`, prefixed with `[data-theme="dark"]`.

---

## 4. Research stories design

### 4.1 The idea

A client should finish a story understanding **how an analyst thinks**: what the business does, whether it is growing, whether it is becoming more profitable, whether profit becomes cash, what the market is paying, what the chart shows, what happened recently, and what could go right or wrong. Each chapter is a **question with a one-sentence answer**, a **key number**, **one visual**, **the idea in plain words**, **terms to learn**, and a **link to the next question**. Four acts frame the journey:

| Act | Equity chapters (BLS Polymers, Technocraft Ventures) | Commodity chapters (MCX GOLD) |
| --- | --- | --- |
| I · The business | 1 What does it actually do? (flow diagram) | 1 What are you actually buying with MCX GOLD? (flow) |
| II · The numbers (fundamental analysis) | 2 Is the business growing? (sales bars) · 3 Is it becoming more profitable? (margin line and profit bars) · 4 Does that profit turn into cash? (profit and cash-flow bars, negatives below zero) · 5 What is the market paying for it? (P/E lesson on the real latest price) | 2 Who is buying gold right now? (demand bars) · 3 What moves the price? (cause-and-effect cards) · 4 What does one lot mean in rupees? (lot calculator) |
| III · The market (technical analysis) | 6 What does the price chart say? (candles, 20/50-day averages, volume, RSI and generated readings) · 7 What has happened recently? (timeline linked to chapters) | 5 Chart (GOLDBEES proxy, labelled) · 6 What has happened recently? |
| IV · The verdict | 8 What could go right, and what could go wrong? (two sides, three qualitative scenarios, what would change the view) · 9 What should you remember? (three takeaways, concept of the day) | 7 Both sides · 8 Takeaways |

**What connects the story:** the hero chart marks the dated developments from chapter 7. The timeline links each development to the chapters it affects. Every chapter ends with "Next · <next question>". The key numbers in the hero (latest close, change since the first session, sales growth, operating margin) recur in their chapters.

### 4.2 Story page anatomy

```
DESKTOP ≥1001 px                                        PHONE ≤1000 px
┌──────────────────────────────────────────────┐        ┌──────────────────────┐
│ Research stories / BLS Polymers              │        │ ← My portfolio  ✦  ☾ │  reader top bar (clients)
│ EQUITY STORY · NSE: BLSPOLY · POLYMER …      │        ├──────────────────────┤
│ BLS Polymers                     (serif 68px)│        │ BLS Polymers         │
│ Hook: two sentences (serif 24px)             │        │ Hook…                │
│ Reviewed · 9 chapters · not advice           │        │ ┌────────┬─────────┐ │
│ [Refresh market data] (admins only)          │        │ │₹311.10 │ +15.7%  │ │ stats 2×2
│ ┌──────┬──────────┬───────────┬──────────┐   │        │ ├────────┼─────────┤ │
│ │Close │Since 1st │Sales growth│Op margin │   │        │ │11% /yr │ 12.0%   │ │
│ └──────┴──────────┴───────────┴──────────┘   │        │ └────────┴─────────┘ │
│ ▁▂▃▂▁▂▅▆▆●▇▆▇█  baseline chart + event dots   │        │ hero chart 190 px    │
├──────────┬───────────────────────────────────┤        ├──────────────────────┤
│IN THIS   │ ACT I · The business              │        │[1 What it does][2 Gr…│ sticky chips
│STORY     │ CHAPTER 1                         │        │ ACT I · The business │
│I · …     │ What does BLS Polymers do?        │        │ Chapter 1 …          │
│ 1 …  ◄── │ Answer sentence                   │        │ flow cards stacked ↓ │
│II · …    │ [1 → 2 → 3 → 4] flow cards        │        │ …                    │
│ 2 …      │ The idea (accent panel)           │        │                      │
│ (sticky) │ Learn the terms (chips) Next · …  │        │                      │
└──────────┴───────────────────────────────────┘        └──────────────────────┘
```

- A 3 px reading-progress bar sits at the very top of the viewport.
- The chapter rail highlights the current chapter (IntersectionObserver) and ticks chapters already seen (`localStorage` key `av_story_read:<asset_id>`).
- The lesson dialog opens from any term chip, shows the definition, why it matters, the formula, a **live calculator** when the term has one (P/E, P/B, EPS, face-value dividend, MCX lot, operating margin, CAGR), the limitation and a concept check, and can save the term to the vocabulary notebook.

### 4.3 Library page anatomy

A hero ("Learn the market one story at a time"), then a responsive grid of **story cards**. Each card shows the kicker, name, hook, a **sparkline of the stored real prices**, the latest close, the change since the first session (or "Past year" for full histories), the chapter count, a "Read the story →" link and reading progress ("3 of 9 chapters read" or "Finished"). Below the grid sit "Ask for a story", the request form with zero provider calls, and the request list, where admins also get Approve and Decline.

### 4.4 Data and honesty rules

| Element | Source | Rule |
| --- | --- | --- |
| Hook, answers, flow, optimism, caution, scenarios, takeaways | `portal/backend/research_stories.py` (editorial) | Only facts present in `research_profiles.py` or computable from the reviewed figures. Cite source numbers like `[2]`. |
| Annual sales, operating profit, net profit, operating cash flow | `story["fundamentals"]["rows"]` (₹ crore, from research profile tables) | Charts and sentences come from `build_fundamental_story()`. Never type derived numbers by hand. |
| Price charts and technical readings | Stored snapshot from `fetch_stock_candles(symbol, "1y", "1d")`, passed through `build_technical_snapshot()` | Refreshed by the daily job (19:07 IST) or an admin button. Today's candle is dropped before 15:45 IST. Indicators that need more history are explained, not faked. |
| Gold chart | `GOLDBEES.NS` | Always labelled "proxy" with the explanation note |
| Development scenarios (`PILOT_FORECASTS`) | `stock_analysis/fixtures.py` | Admin-only collapsible "Sample scenario model (admins only, unvalidated)" |
| Disclaimers | Template | "Educational content, not investment advice", "Scenarios describe possibilities to watch, not predictions or price targets", and "Price descriptions … describe the past only" |

### 4.5 Client access

- **Settings → Research stories → "Let signed-in clients read published research stories"** saves setting `analysis_client_access=on|off` (default off).
- When the switch is on, clients get a **"Learn · Research stories"** link in the portal sidebar and can open `/analysis`, stories and their vocabulary.
- Clients see a focused **reader shell**: a sticky top bar with "← My portfolio", the brand and the theme toggle. There is no admin sidebar and there are no admin controls. Drafts, the refresh button and sample scenarios stay hidden.
- Clients can submit research requests, which make zero provider calls. Only admins approve.

### 4.6 Accessibility, printing and performance

- Every chart has `role="img"` and an `aria-label` that states the values. The answers and readings repeat the key facts in text.
- The lesson dialog uses native `<dialog>`, which closes on Escape and returns focus to the trigger. The rail and chips use real links.
- `prefers-reduced-motion` disables smooth scrolling and card hover motion.
- Print and PDF: the rail, progress bar, chips and "Next" links are hidden, chapters avoid page breaks and light colours apply.
- Page weight: story CSS is about 15 KB and story JavaScript about 15 KB. Lightweight Charts is already bundled. There are no network calls besides lesson APIs.

### 4.7 Content style guide for future stories

- Write for a school-leaver: short sentences, define terms in the "idea" box, and keep any formula visible.
- Each answer is one or two sentences that **answer the question**: "Yes. Sales grew about 11% a year…", not "In this chapter we look at…".
- Put facts in `optimism` and `caution`, each with its source number. Scenarios are qualitative.
- Avoid "buy", "sell", "target" and "will". Prefer "could", "watch", "if…then".
- Keep the reviewed date current, and re-review stories after results.

### 4.8 Adding a new story (procedure)

1. Add the asset to `stock_analysis/fixtures.py` (`PILOT_ASSETS` and so on), following the existing pattern, or to the future asset registry.
2. Add a research profile in `research_profiles.py` (summary, why, overview, sources, news, watch, drivers).
3. Add a story in `research_stories.py`: kicker, hook, `market` (Yahoo symbol, label, unit, subject), `fundamentals.rows`, `chapters` (reuse the kinds), `events`, `optimism`, `caution`, `scenarios`, `takeaways` and `lesson_term`.
4. Run the admin "Refresh market data" on the new story, check it in both themes on a phone, then publish.

---

## 5. Implementation phases

### Phase 0: Prepare (no code changes)

1. Read `AGENTS.md`, `portal/AGENTS.md` and this plan. Skim `stock_analysis/IMPLEMENTATION_PLAN.md` §1–§5 for context only.
2. Create the venv (§0.3) and run both test suites. Record the counts: currently 36 portal tests and 13 `stock_analysis` tests, all passing.
3. Make an untouched "before" copy for comparisons:
   `rsync -a --exclude .venv --exclude graphify-out --exclude '__pycache__' ./ /tmp/av-before/`
4. Prepare QA data (Appendix C §C1): copy `commission.db` to `/tmp/av-qa/qa.db` and seed it. Make a second copy `/tmp/av-qa/qa-before.db`.
5. Install Playwright locally for QA only: `.venv/bin/pip install playwright` (do **not** add it to requirements). If Google Chrome is not installed, run `.venv/bin/python -m playwright install chromium` and set `QA_CHANNEL=""`.

### Phase 1: Dark theme

| Step | Action | Source |
| --- | --- | --- |
| 1.1 | Save the codemod outside the repository (`/tmp/dark_bridge_codemod.py`) and run `python /tmp/dark_bridge_codemod.py .`. **Expected output:** `changed_per_file` = `_macros.html 5, alerts.html 76, base.html 4, charts.html 58, client_detail.html 199, clients.html 26, dashboard.html 9, holdings.html 70, pay.html 15, portal.html 193, todays_trades.html 20, trade_form.html 5, trades.html 7, uploads.html 1, style.css 526`, `manual_counts` = `script-colour 64, alpha-hex 15, rgba-other 12`. If your numbers differ, the files changed after this plan was written. Review the report before continuing. | Appendix A §A1 |
| 1.2 | Create `portal/static/theme-dark.css` | §A2 |
| 1.3 | Run `python /tmp/style_finalize.py .` to delete the old "Phase 4" dark block from `style.css`, keep its light rules and add `.sr-only`, `.check-row` and `.theme-choice` | §A3 |
| 1.4 | Replace `portal/static/theme.js` | §A4 |
| 1.5 | Run `python /tmp/chart_patch.py .` to update chart colours and theme switching in `charts.html` and `portal.html` | §A5 |
| 1.6 | Apply `base.html.diff`: theme-colour meta before `theme.js`, `theme.js?v=4`, cookie-based server rendering, `theme-dark.css` link and the `app_footer` block. **Note:** this removes the footer from every admin page until Phase 2 adds it back to the Overview. Do Phases 1 and 2 in the same session. | §A6 |
| 1.7 | Apply `settings.html.diff` (Research stories switch and Appearance control) and `web.py.diff` (saves `analysis_client_access`, exposes it to the portal). Keep the switch **off** until Phase 5. | §A7, §A8 |
| 1.8 | Restart the server. Use `patch -p1 --dry-run < file.diff` first. If a hunk fails, apply that hunk by hand. Each diff is small and shows its context lines. | — |

**Verify Phase 1**

- Both test suites pass. The new tests arrive later.
- Run two servers: **before** from `/tmp/av-before` on port 5077 with `qa-before.db`, and **after** from the repository on 5078 with `qa.db`, both with `AWS_LAMBDA_FUNCTION_NAME=off` and `ADMIN_PASSWORD=AdminPass12345`. Then:
  - `QA_BASE=http://127.0.0.1:5078 QA_THEMES=dark python qa_dark_audit.py` prints `DARK SUMMARY: 0 contrast failures, 0 unexpected light surfaces` and exits 0.
  - `QA_BEFORE=http://127.0.0.1:5077 QA_AFTER=http://127.0.0.1:5078 python qa_light_equivalence.py` prints `TOTAL DIFFS 0` or only `.ticker-pulse` lines.
- Toggle the theme on the Charts page with a stock loaded. Candles, volume, target lines and the OHLC legend change colour without reloading.
- Settings → Appearance → "Match device". Then switch the OS or emulated colour scheme; the page follows without reloading.

### Phase 2: Footer

1. Apply `dashboard.html.diff`, which imports `brand_story` and renders it in the `app_footer` block.
2. Apply `portal.html.diff`, which moves `brand_story()` to the end of the Overview tab panel (`<footer class="portal-brand-footer">`) and adds the "Research stories" sidebar link, which shows only when the switch is on.
3. Add `portal/tests/test_theme.py` (Appendix B §B9).

**Verify:** the "Why Alder & Vane?" note appears on `/` and on the client Overview tab only. Run `qa_light_equivalence.py` again; it ignores the footer elements by design. Run `test_theme.py`.

### Phase 3: Story calculations (`stock_analysis`)

1. Create `stock_analysis/calculations/technicals.py` and `fundamentals.py` (Appendix B §B1 and §B2).
2. Apply `glossary.py.diff`: seven new terms (operating margin, CAGR, moving average, volatility, drawdown, receivable days, real yield) and two calculators (operating margin, CAGR) (§B3).
3. Add `stock_analysis/tests/test_story_calculations.py` and `test_story_glossary.py` (§B4).

**Verify:** `.venv/bin/python -m unittest discover -s stock_analysis/tests` passes 23 tests. The BLS figures must be: sales growth 11.0% a year, operating margin 4.3% → 12.0%, cash conversion 0.62× over five years and 1.30× in FY2026.

### Phase 4: Research stories (backend and pages, one session)

Do the whole phase before starting the server, because the routes need the new templates.

1. **Storage:** apply `database.py.diff` (local SQLite table `analysis_market_snapshots`) and add `portal/supabase/migrations/017_analysis_market_snapshots.sql`. Apply `analysis_repository.py.diff`, which adds `get_market_snapshot` and `save_market_snapshot`.
2. **Content:** create `portal/backend/research_stories.py` (§B5).
3. **Market adapter:** create `portal/backend/analysis_market.py` (§B6). It drops today's candle before 15:45 IST and stores the snapshot.
4. **Routes:** replace `portal/backend/analysis_routes.py` with §B7. This adds the client-access switch check, story rendering, sparklines for the library, cron refresh of snapshots and the admin "refresh-market" route.
5. **Templates:** create `templates/analysis/story.html`, `_reader.html` and the new `index.html`. Apply `glossary.html.diff` (lesson buttons and the dialog) and `detail.html.diff`, which keeps `detail.html` as the fallback for assets without a story (§B8).
6. **Static:** create `analysis-story.css`, `analysis-story.js` and `analysis-glossary.js`. Run `python /tmp/split_analysis_js.py .`, which creates `analysis-forecast.js` and deletes `analysis.js` (§B8).
7. **Tests:** add `portal/tests/test_research_stories.py` and apply `test_analysis.py.diff`, which updates the old story-page strings (§B9).
8. Restart the server. As admin, open each story and press **Refresh market data**. The page then shows the hero chart, technical chart, RSI and readings.

**Verify:** both suites pass, with 47 portal tests. Visit `/analysis` and all three stories in both themes at 390 px and 1440 px with no console errors. The admin-only "Sample scenario model" opens and draws: `#forecast-chart-container` contains an `<svg>` (this chart is SVG, not a canvas; only the price/RSI charts use canvas), and each horizon button (1W–1Y) redraws it. A lesson chip opens the dialog and its calculator shows a result. `qa_dark_audit.py` still exits 0.

### Phase 5: Client access rollout

1. As a client with the switch off, `/analysis` returns 403.
2. Admin: **Settings → Research stories → tick → Save**.
3. As the client: the portal sidebar shows "Learn · Research stories". `/analysis` shows the reader shell, stories open without admin controls or sample scenarios, and the vocabulary works. A client POST to `/analysis/admin/assets/<id>/refresh-market` returns 403.
4. Leave the switch in the state the owner chooses. The default is off.

### Phase 6: Full QA

Run everything in Appendix C: both suites, the dark audit (exit 0), the light equivalence and the manual checklist (§C5) on a 390 px phone viewport and a 1440 px desktop, in light, dark and "Match device". Check an installed-app launch on iOS and Android if a device is available.

### Phase 7: Documentation and release preparation

1. `portal/PROJECT_SUMMARY.md`: update the "Analysis workspace" paragraph (stories, snapshots, client switch, proxy gold chart) and the CSS line (`theme-dark.css`, bridge tokens).
2. `REPO_STRUCTURE.txt`: add `theme-dark.css`, `analysis-story.css`, `analysis-story.js`, `analysis-glossary.js`, `analysis-forecast.js`, `analysis/story.html`, `analysis/_reader.html`, `research_stories.py`, `analysis_market.py`, migration 017, `calculations/technicals.py` and `fundamentals.py`, the new tests and this plan folder. Also add the analysis files that the inventory already misses (`analysis_routes.py`, `analysis_repository.py`, `research_profiles.py`, `templates/analysis/`, `analysis.css`, `theme.js`, `_theme_toggle.html`, migration 016).
3. `TO-DO-BY-SIAM.md`: apply migration **017** in Supabase before deploying. Confirm the daily workflow `analysis-news.yml` reports `market_refreshed` for all three assets after deploy. Decide when to enable client access.
4. Run `graphify update .`.
5. Report the test counts, audit summaries, anything not verified (for example a physical iOS launch) and the backlog items left for approval. Do not deploy unless asked.

---

## 6. Acceptance criteria

| Area | Criterion |
| --- | --- |
| Light mode | `qa_light_equivalence.py`: zero colour differences apart from `.ticker-pulse`, on every page except Settings (new sections) and the Analysis pages (redesigned by request) |
| Dark mode | `qa_dark_audit.py`: 0 contrast failures and 0 unexpected light surfaces across 60 dark audits. No aubergine-on-dark text. Primary buttons are clearly visible. |
| Theme control | Light, Dark and Match device. The choice persists across reloads and pages. Match device follows OS changes live. Invalid stored values fall back to light. No flash of the wrong theme. |
| Phones and app | No horizontal scrolling at 390 px. Drawers, dialogs and the pop-up alert are readable in dark. The `theme-color` meta follows the theme. The server renders `black` status bar style for dark. |
| Charts | Every chart is readable in both themes and recolours on toggle without reload |
| Footer | The brand note appears only on admin Overview and client Overview |
| Stories | All three stories render all chapters in both themes. Page views make zero provider calls (test enforced). Snapshot refresh works by cron and by the admin button, and is admin-only. Short histories are explained. The gold proxy is labelled. Sample scenarios are admin-only. |
| Client access | Off by default. When on: portal link, reader shell, no admin controls, own requests and vocabulary |
| Tests | Portal suite of 47 and analysis suite of 23 pass |

---

## 7. Upgrade backlog (not in scope unless the owner approves)

| # | Item | Effect on light mode | Size |
| --- | --- | --- | --- |
| B1 | **Fix sticky headers site-wide:** `html, body, .app-shell { overflow-x: hidden; overflow-x: clip; }`. The portal's sticky top bar then works as designed. | Yes (the top bar stays visible while scrolling) | XS |
| B2 | **Drawer shadow bleed:** add `.portal-sidebar:not(.open) { box-shadow: none; }` inside the `max-width: 820px` media query | Yes (removes a grey strip on the left edge) | XS |
| B3 | **Tap targets ≥ 44 px** for trade-card checkboxes, info "ⓘ" buttons and chart ± buttons | Yes (slightly larger controls) | S |
| B4 | **Light contrast:** darken `#9eb09e` small text to `#6b7f6b`, and darken `.mtd-label`, `.mac-label` and `.section-number` greys one step | Yes (subtle) | S |
| B5 | **Minimum text 10 px** for sidebar labels and tags (currently 8–9 px) | Yes | S |
| B6 | Phone **Trade ledger filters** in a collapsible "Filters" panel, saving about 1.5 screens before results | Yes (layout) | M |
| B7 | Portal **bottom tab bar** on phones (Overview, Holdings, Trades, Charts, Stories) for an app-like feel | Yes | M |
| B8 | **Theme toggle on sign-in, payment and submission pages** | No (new control) | XS |
| B9 | Story **"Download PDF"** button (`window.print()`, print CSS exists) and **copy chapter link** buttons, so stories can be shared and sold | No | S |
| B10 | **"What changed since your last visit"** on stories (compare the stored snapshot with the last one seen) and an optional push notification when a story updates | No | M |
| B11 | **Valuation with reviewed per-share data:** add reviewed EPS and book value to each story and compute P/E and P/B with sources | No | S |
| B12 | **MCX data** replaces the GOLDBEES proxy once licensed (TO-DO-BY-SIAM) | No | M |
| B13 | Move remaining inline styles in `portal.html` and `client_detail.html` into classes (maintainability) | No (if done carefully) | L |
| B14 | Delete the stale root `templates/` folder after confirming nothing references it | No | XS |
| B15 | Fix fixture `Series.provider_instrument_id` `TECHVENT.NS` → `TECHNOCRAF.NS`, and use one cache-busting version for `analysis.css` | No | XS |
| B16 | **Compliance review before charging for stories.** In India, research reports with price views provided for a fee can fall under the SEBI (Research Analysts) Regulations. Keep stories educational, and take legal advice before selling them. | — | — |

---

## 8. Risks, pitfalls and troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| A template edit has no effect | Jinja template cache (debug off) | Restart the server |
| 500 error with `Object of type Undefined is not JSON serializable` | `tojson` on a missing story key | Use `story.get('key')` |
| Sticky rail or chips scroll away | An ancestor has `overflow-x: hidden` | The story CSS includes the `:has(.story)` clip fix. Browsers without `:has()` degrade gracefully. |
| Two dialogs, or a dialog inside `<head>` | Inserted before every `{% endblock %}` | Insert only before the **content** block's `{% endblock %}` |
| P/E slider script also grabs the lot calculator | Shared class | Valuation uses `.story-pe`. The lot lesson uses `.story-lot`. |
| Volume shows "0.2× average" in the morning | Today's partial candle | `_complete_sessions()` drops it before 15:45 IST. Snapshots normally refresh at 19:07 IST. |
| Story charts empty after deploy | No snapshot yet | Press **Refresh market data**, or wait for the daily job. Apply migration 017 in Supabase first. |
| Light colours changed slightly | A colour was edited by hand instead of bridged | Re-run the light equivalence check and restore the original literal as the `var()` fallback |
| Dark text invisible on a new component | A raw dark colour was used | Use `var(--dk-ink, #…)` or a variable |
| Very long screenshots repeat the header | Chrome capture limit | Not a bug. Capture viewport-sized sections. |
| A `patch` hunk fails | The file changed since this plan was written | Apply the hunk by hand using its context lines. Re-run the tests and QA. |

Security notes: every new form includes `{{ csrf() }}`. Admin-only routes use `admin_only_required`. External links use `rel="noopener noreferrer"`. Story content is rendered with Jinja autoescaping. Do not mark any story text `|safe`.

---

## 9. Appendix index

- **Appendix A: Dark theme** — §A1 codemod · §A2 `theme-dark.css` · §A3 `style_finalize.py` · §A4 `theme.js` · §A5 `chart_patch.py` · §A6 `base.html.diff` · §A7 `settings.html.diff` · §A8 `web.py.diff` · §A9 `dashboard.html.diff` and `portal.html.diff`
- **Appendix B: Research stories** — §B1 `technicals.py` · §B2 `fundamentals.py` · §B3 `glossary.py.diff` · §B4 `stock_analysis` tests · §B5 `research_stories.py` · §B6 storage (`database.py.diff`, migration 017, `analysis_repository.py.diff`, `analysis_market.py`) · §B7 `analysis_routes.py` · §B8 templates and static files · §B9 portal tests
- **Appendix C: QA** — §C1 seeding · §C2 running two servers · §C3 `qa_dark_audit.py` · §C4 `qa_light_equivalence.py` · §C5 manual checklist
