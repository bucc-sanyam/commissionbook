# Appendix A: Dark theme code

Use with `PLAN.md` Phase 1 (and Phase 2 for §A9). Run tools from the repository root. Save one-off tools such as the codemod, `style_finalize.py` and `chart_patch.py` **outside** the repository (for example `/tmp/`) and do not commit them.

Order: §A1 codemod → §A2 dark stylesheet → §A3 `style.css` finalise → §A4 `theme.js` → §A5 chart patch → §A6 `base.html` → §A7 `settings.html` → §A8 `web.py`. Phase 2 then applies §A9.

### A1. Colour bridge codemod (`/tmp/dark_bridge_codemod.py`)

Run: `python /tmp/dark_bridge_codemod.py .` (add `--dry-run` to preview). It rewrites `portal/templates/**/*.html`, `portal/static/style.css` (above the old "Phase 4" marker) and `portal/static/analysis.css`, and writes `dark_bridge_report.json` next to the script.

Expected summary on the repository as of 8 Dec 2026 (1,234 replacements): `changed_per_file` = `_macros.html 5, alerts.html 76, base.html 4, charts.html 58, client_detail.html 199, clients.html 26, dashboard.html 9, holdings.html 70, pay.html 15, portal.html 193, todays_trades.html 20, trade_form.html 5, trades.html 7, uploads.html 1, style.css 526`, and `manual_counts` = `script-colour 64, alpha-hex 15, rgba-other 12`.

The reported manual items are already handled. Do **not** edit them by hand:

| Report group | Where | Handled by |
| --- | --- | --- |
| `script-colour` (64) | Lightweight Charts setup and legend in `charts.html` and `portal.html` | §A5 `chart_patch.py`. The initial `createChart` colours stay as they are, because `chartThemeOptions()` overrides them immediately in both themes. |
| `alpha-hex`: `.topbar`, `.client-portal-topbar` backgrounds | style.css | `theme-dark.css` §4 (translucent dark bar with blur) |
| `alpha-hex`: input focus outline, `.dropzone:focus-visible` | style.css | `theme-dark.css` §3 and §11 |
| `alpha-hex`: `.modal::backdrop`, `.analysis-dialog::backdrop`, modal, popover and toast shadows | style.css / analysis.css | `theme-dark.css` §6 |
| `alpha-hex`: `.btn-primary` and `.segmented` shadows | style.css | `theme-dark.css` §5 and §9 (`box-shadow: none`) |
| `alpha-hex`: `.tiny-tag` border, `.kpi-featured .stat-pill`, tooltip and thumb shadows | style.css | Acceptable as is: translucent, and readable on both themes |
| `rgba-other`: acknowledged-row green tints, ticker badges, price-flash animations, alert backdrop | style.css | Acceptable as is: translucent tints read correctly on dark |
| `rgba-other`: `.client-sidebar-btn.active .tiny-tag` | style.css | `theme-dark.css` §4 |

Never touch `portal/static/upload.js` (`fillStyle = "#fff"` prepares images for OCR).

````python
#!/usr/bin/env python3
"""Dark-theme bridge codemod for Alder & Vane.

Wraps hard-coded colours in templates and stylesheets as
``var(--dk-<token>, <original colour>)``. The ``--dk-*`` custom properties are
defined only under ``[data-theme="dark"]``, so light mode keeps the original
colour through the var() fallback, while dark mode receives a semantic token.

Usage:  python dark_bridge_codemod.py <repo_root> [--dry-run]
Prints a summary and writes dark_bridge_report.json next to this script.
Idempotent: colours already inside var(--dk-..., ...) are skipped.
"""
import colorsys
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

COLOR = re.compile(
    r"(?<![\w&#-])(#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})(?![0-9a-zA-Z_-])"
    r"|(?<![\w-])(?:white|black)(?![\w-])"
    r"|rgba?\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*(?:,\s*[\d.]+\s*)?\))"
)
ALWAYS_DARK = re.compile(
    r"\.sidebar|\.nav-link|\.nav-label|\.nav-active|\.workspace-|\.portal-nudge|\.nudge-|"
    r"\.auth-story|\.brand-dot|scrim|\.portal-nav-btn|\.portal-sidebar|\.sidebar-account|\.account-avatar"
)
FAMILY_TOKEN = {"green": "pos", "red": "neg", "amber": "warn", "gold": "warn", "blue": "info", "plum": "accent"}
report = {"changed": Counter(), "tokens": Counter(), "manual": defaultdict(list), "files": Counter()}


def to_rgb(text):
    t = text.lower()
    if t == "white":
        return (255, 255, 255, 1.0)
    if t == "black":
        return (0, 0, 0, 1.0)
    if t.startswith("rgb"):
        parts = [p.strip() for p in t[t.index("(") + 1:-1].split(",")]
        a = float(parts[3]) if len(parts) == 4 else 1.0
        return (int(parts[0]), int(parts[1]), int(parts[2]), a)
    h = t[1:]
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h)
    a = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def family_of(r, g, b):
    rf, gf, bf = r / 255, g / 255, b / 255
    hue = colorsys.rgb_to_hsv(rf, gf, bf)[0] * 360
    chroma = max(rf, gf, bf) - min(rf, gf, bf)
    light = (max(rf, gf, bf) + min(rf, gf, bf)) / 2
    if 270 <= hue < 345:
        fam = "plum"
    elif hue >= 345 or hue < 15:
        fam = "red"
    elif hue < 50:
        fam = "amber"
    elif hue < 75:
        fam = "gold"
    elif hue < 175:
        fam = "green"
    else:
        fam = "blue"
    return fam, chroma, light


def role_of(prop):
    p = prop.strip().lower()
    if p == "accent-color":
        return "accent"
    if p.startswith("--"):
        return "custom"
    if any(k in p for k in ("border", "outline", "stroke", "shadow", "decoration", "column-rule", "caret", "scrollbar")):
        return "line"
    if p.startswith("background") or p == "fill":
        return "surface"
    if p in ("color", "-webkit-text-fill-color"):
        return "text"
    return "other"


def pick(colour, role):
    r, g, b, a = to_rgb(colour)
    if colour.lower().startswith("rgb") and not (r == g == b == 255 and a >= 0.5):
        return None, "rgba-other"
    if colour.lower().startswith("rgb"):
        return ("overlay" if role == "surface" else None), None
    if a < 1:
        return None, "alpha-hex"
    fam, chroma, light = family_of(r, g, b)
    threshold = {"text": 0.08 if fam == "plum" else 0.15, "surface": 0.045, "line": 0.06, "accent": 0.06}.get(role, 1)
    neutral = chroma < threshold
    if role == "text":
        if neutral:
            if light < 0.35:
                return "ink", None
            if light < 0.62:
                return "muted", None
            if light < 0.85:
                return "faint", None
            return None, None  # light text: usually sits on a fill; handled by on-fill pairing
        return FAMILY_TOKEN[fam], None
    if role == "surface":
        if neutral:
            if light >= 0.985:
                return "surface", None
            if light >= 0.90:
                return "surface-2", None
            return "surface-3", None
        return (FAMILY_TOKEN[fam] + "-soft") if light >= 0.80 else FAMILY_TOKEN[fam], None
    if role == "line":
        if neutral:
            return ("line" if light >= 0.80 else "line-strong"), None
        return (FAMILY_TOKEN[fam] + "-line") if light >= 0.60 else FAMILY_TOKEN[fam], None
    if role == "accent":
        return ("accent" if neutral else FAMILY_TOKEN[fam]), None
    return None, "unknown-property"


def property_before(text, idx):
    head = text[:idx]
    seg = re.split(r"[;{}]|\{\{|\}\}|\{%|%\}", head)[-1]
    m = re.findall(r"(-{0,2}[A-Za-z][A-Za-z0-9-]*)\s*:", seg)
    if m:
        return m[-1]
    # Inside a Jinja expression such as `background: {{ '#a' if x else '#b' }}` the
    # property precedes the opening `{{`; both branches share it.
    opening = head.rfind("{{")
    if opening != -1 and head.rfind("}}") < opening:
        outer = re.split(r"[;{}]", head[:opening])[-1]
        m = re.findall(r"(-{0,2}[A-Za-z][A-Za-z0-9-]*)\s*:", outer)
        if m:
            return m[-1]
    return None


def transform_block(block, where, selector=""):
    """Rewrite one declaration block (style attribute body or CSS rule body)."""
    if selector and ALWAYS_DARK.search(selector):
        return block
    out, last, fills = [], 0, []
    for m in COLOR.finditer(block):
        colour = m.group(0)
        before = block[:m.start()]
        if re.search(r"var\(--dk-[a-z0-9-]+,\s*$", before):
            continue
        prop = property_before(block, m.start())
        if prop is None:
            report["manual"]["no-property"].append(f"{where}: …{block[max(0, m.start() - 50):m.end() + 10].strip()}")
            continue
        role = role_of(prop)
        if role in ("custom", "other"):
            report["manual"][role + "-property"].append(f"{where}: {prop}: {colour}")
            continue
        token, problem = pick(colour, role)
        if problem:
            if problem != "rgba-other" or role != "line":
                report["manual"][problem].append(f"{where}: {prop}: {colour}")
            continue
        if token is None:
            continue
        if role == "surface" and token in FAMILY_TOKEN.values():
            fills.append(token)
        out.append(block[last:m.start()])
        out.append(f"var(--dk-{token}, {colour})")
        last = m.end()
        report["tokens"][token] += 1
        report["changed"][where.split(":")[0]] += 1
    out.append(block[last:])
    result = "".join(out)
    accent_fill = re.search(r"background(?:-color)?\s*:\s*var\(--(?:green|green-dark)\)", result)
    if fills or accent_fill:
        on = "on-" + (fills[0] if fills else "accent")

        def on_fill(mm):
            report["tokens"][on] += 1
            return f"{mm.group(1)}var(--dk-{on}, {mm.group(2)})"
        result = re.sub(r"((?<![\w-])color\s*:\s*)(#fff(?:fff)?|white)(?![\w-])", on_fill, result, flags=re.I)
    return result


def css_rules(text, where, start_line=1):
    """Walk CSS, rewriting declarations rule by rule (handles nested @media)."""
    out, i, depth_preludes, buf_start = [], 0, [], 0
    pieces, pos = [], 0
    token = re.compile(r"/\*.*?\*/|\"(?:\\.|[^\"])*\"|'(?:\\.|[^'])*'|[{}]", re.S)
    stack = []
    for m in token.finditer(text):
        t = m.group(0)
        if t == "{":
            prelude = text[pos:m.start()]
            prelude = re.split(r"[;}]", prelude)[-1].strip()
            stack.append(prelude)
            pieces.append(text[pos:m.end()])
            pos = m.end()
        elif t == "}":
            body = text[pos:m.start()]
            selector = stack[-1] if stack else ""
            if selector and not selector.startswith("@") and selector.strip() not in (":root",):
                line = start_line + text[:pos].count("\n")
                body = transform_block(body, f"{where}:{line} {selector[:60]}", selector)
            pieces.append(body + "}")
            if stack:
                stack.pop()
            pos = m.end()
    pieces.append(text[pos:])
    return "".join(pieces)


def process_css_file(path):
    text = path.read_text(encoding="utf-8")
    marker = "/* Phase 4: Website-wide dark theme tokens */"
    head, sep, tail = text.partition(marker)
    new = css_rules(head, path.name) + sep + tail
    return text, new


def process_template(path):
    text = path.read_text(encoding="utf-8")
    scripts = [(m.start(), m.end()) for m in re.finditer(r"<script\b.*?</script>", text, re.S | re.I)]

    def in_script(i):
        return any(s <= i < e for s, e in scripts)

    def style_attr(m):
        if in_script(m.start()):
            return m.group(0)
        line = text[:m.start()].count("\n") + 1
        return m.group(1) + transform_block(m.group(2), f"{path.name}:{line}") + m.group(3)

    new = re.sub(r'(\bstyle=")([^"]*)(")', style_attr, text, flags=re.S)
    new = re.sub(r"(<style\b[^>]*>)(.*?)(</style>)",
                 lambda m: m.group(1) + css_rules(m.group(2), path.name) + m.group(3), new, flags=re.S | re.I)
    for s, e in scripts:
        for cm in re.finditer(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)", text[s:e]):
            line = text[:s + cm.start()].count("\n") + 1
            report["manual"]["script-colour"].append(f"{path.name}:{line}: {cm.group(0)}")
    return text, new


def main():
    root = Path(sys.argv[1]).resolve() / "portal"
    dry = "--dry-run" in sys.argv
    targets = [(p, process_template) for p in sorted(root.glob("templates/**/*.html"))]
    targets += [(root / "static" / "style.css", process_css_file), (root / "static" / "analysis.css", process_css_file)]
    for path, fn in targets:
        old, new = fn(path)
        if new != old:
            report["files"][str(path.relative_to(root))] += 1
            if not dry:
                path.write_text(new, encoding="utf-8")
    summary = {
        "changed_per_file": dict(report["changed"]),
        "tokens": dict(report["tokens"].most_common()),
        "manual_counts": {k: len(v) for k, v in report["manual"].items()},
        "manual": {k: v for k, v in report["manual"].items()},
    }
    Path(__file__).with_name("dark_bridge_report.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False))
    print(json.dumps({k: summary[k] for k in ("changed_per_file", "tokens", "manual_counts")}, indent=1))


if __name__ == "__main__":
    main()
````

### A2. Dark stylesheet

**Target:** `portal/static/theme-dark.css`  
Create this file. It is linked from `base.html` by §A6.

````css
/* =========================================================================
   Alder & Vane: dark theme layer ("Aubergine Night")
   Loaded after style.css on every page. Every selector is scoped to
   [data-theme="dark"], so light mode never reads this file.
   ========================================================================= */

/* 1. Dark-only semantic tokens. Light mode leaves them undefined, so every
      var(--dk-*, <light colour>) falls back to its original light colour. */
[data-theme="dark"] {
  color-scheme: dark;
  --dk-bg: #211e22;
  --dk-surface: #2c272d;
  --dk-surface-2: #342e35;
  --dk-surface-3: #3d363e;
  --dk-sunken: #1c191d;
  --dk-ink: #eee7ed;
  --dk-ink-2: #d9d0d8;
  --dk-muted: #bbb0bc;
  --dk-faint: #a196a2;
  --dk-line-soft: #3a333b;
  --dk-line: #4b424d;
  --dk-line-strong: #7d717f;
  --dk-overlay: rgba(44, 39, 45, .92);
  --dk-backdrop: rgba(10, 8, 11, .66);

  --dk-accent: #deb4d1;
  --dk-accent-strong: #ecc9e2;
  --dk-accent-fill: #c995bb;
  --dk-accent-fill-hover: #d6a9c9;
  --dk-accent-soft: #3b2e39;
  --dk-accent-line: #6b4f64;
  --dk-on-accent: #211e22;

  --dk-pos: #9cd6bc;
  --dk-pos-soft: #1e3128;
  --dk-pos-line: #345c4a;
  --dk-on-pos: #0f2219;
  --dk-neg: #f3b2a6;
  --dk-neg-soft: #3a2427;
  --dk-neg-line: #6e3f41;
  --dk-on-neg: #2b1313;
  --dk-warn: #dec17f;
  --dk-warn-soft: #362d1c;
  --dk-warn-line: #6b5528;
  --dk-on-warn: #241b08;
  --dk-info: #9ccbf0;
  --dk-info-soft: #1c2934;
  --dk-info-line: #2f4c66;
  --dk-on-info: #0c1a25;

  --dk-chart-up: #5fbf94;
  --dk-chart-down: #e8806f;
  --dk-chart-up-volume: rgba(95, 191, 148, .32);
  --dk-chart-down-volume: rgba(232, 128, 111, .32);
  --dk-chart-bg: #211e22;
  --dk-chart-grid: #302a31;
  --dk-chart-text: #bbb0bc;
  --dk-chart-crosshair: #6a5f6c;

  /* 2. Legacy light tokens remapped for dark mode. */
  --bg: var(--dk-bg);
  --card: var(--dk-surface);
  --surface: var(--dk-surface);
  --ink: var(--dk-ink);
  --text: var(--dk-ink);
  --muted: var(--dk-muted);
  --subtle: var(--dk-muted);
  --line: var(--dk-line);
  --border: var(--dk-line);
  --border-light: var(--dk-line-soft);
  --text-dark: var(--dk-ink);
  --green: var(--dk-accent);
  --green-dark: var(--dk-accent);
  --mint: var(--dk-accent-soft);
  --lime: var(--dk-accent-soft);
  --soft-accent: var(--dk-accent-soft);
  --accent: var(--dk-accent);
  --accent-hover: var(--dk-accent-strong);
  --on-accent: var(--dk-on-accent);
  --positive: var(--dk-pos);
  --negative: var(--dk-neg);
  --amber: var(--dk-warn);
  --sidebar: #19161a;
  --shadow: none;
}

/* 3. Page, focus and selection */
[data-theme="dark"] body { background: var(--dk-bg); color: var(--dk-ink); }
[data-theme="dark"] ::selection { background: var(--dk-accent-line); color: #fff; }
[data-theme="dark"] :is(button, a, summary):focus-visible { outline-color: var(--dk-accent); }
[data-theme="dark"] :is(input, select, textarea):focus-visible {
  outline: 3px solid rgba(222, 180, 209, .28);
  border-color: var(--dk-accent);
}

/* 4. Shell: sidebar, top bars, drawers */
[data-theme="dark"] :is(.sidebar, .portal-sidebar) { border-right: 1px solid var(--dk-line-soft); }
[data-theme="dark"] .sidebar .nav-link.active,
[data-theme="dark"] .portal-nav-btn.active {
  background: var(--dk-accent-soft);
  color: var(--dk-ink);
  border-color: var(--dk-accent-line);
  box-shadow: inset 3px 0 0 var(--dk-accent);
}
[data-theme="dark"] .sidebar .nav-active-dot { background: var(--dk-accent); }
[data-theme="dark"] .portal-nav-btn.active .tiny-tag { background: var(--dk-accent); color: var(--dk-on-accent); }
[data-theme="dark"] .portal-sidebar-brand .portal-avatar-large { background: var(--dk-accent-soft); color: var(--dk-accent); }
[data-theme="dark"] .client-sidebar-btn.active .tiny-tag { background: rgba(33, 30, 34, .16); color: var(--dk-on-accent); }
[data-theme="dark"] :is(.topbar, .client-portal-topbar) {
  background: rgba(33, 30, 34, .88);
  border-bottom-color: var(--dk-line-soft);
  -webkit-backdrop-filter: blur(12px);
  backdrop-filter: blur(12px);
}
[data-theme="dark"] :is(.portal-breadcrumb-current, .breadcrumb > span:last-child) { color: var(--dk-ink); }
[data-theme="dark"] :is(.topbar-date, .private-label, .theme-toggle, #privacy-toggle, .breadcrumb-root, .portal-breadcrumb-root) { color: var(--dk-muted); }
[data-theme="dark"] .portal-body { background: var(--dk-bg); }

/* 5. Buttons */
[data-theme="dark"] .btn { background: var(--dk-surface); color: var(--dk-ink); border-color: var(--dk-line); }
[data-theme="dark"] .btn:hover { background: var(--dk-surface-2); border-color: var(--dk-line-strong); }
[data-theme="dark"] .btn-primary { background: var(--dk-accent-fill); border-color: var(--dk-accent-fill); color: var(--dk-on-accent); box-shadow: none; }
[data-theme="dark"] .btn-primary:hover { background: var(--dk-accent-fill-hover); border-color: var(--dk-accent-fill-hover); color: var(--dk-on-accent); }
[data-theme="dark"] .btn-primary .spinner-circle { border-color: var(--dk-on-accent); }
[data-theme="dark"] .btn-ghost { background: transparent; border-color: transparent; color: var(--dk-muted); }
[data-theme="dark"] :is(.btn-ghost, .icon-btn):hover { background: var(--dk-surface-2); color: var(--dk-ink); }
[data-theme="dark"] .btn-danger { background: var(--dk-neg-soft); border-color: var(--dk-neg-line); color: var(--dk-neg); }
[data-theme="dark"] .btn-danger:hover { background: #4a2a2e; }
[data-theme="dark"] .icon-btn { color: var(--dk-muted); }
[data-theme="dark"] .icon-btn-danger:hover { background: var(--dk-neg-soft); color: var(--dk-neg); }
[data-theme="dark"] .text-link, [data-theme="dark"] .breakdown-action { color: var(--dk-accent); }
/* Native buttons without a background would show the browser's dark ButtonFace grey. */
[data-theme="dark"] .portal-step { background-color: var(--dk-surface-2); }
[data-theme="dark"] .text-link:hover { color: var(--dk-accent-strong); }

/* 6. Surfaces: cards stay unboxed on the canvas; dialogs and popovers rise */
[data-theme="dark"] :is(.main-content .card, .client-portal-main .portal-card) { background: transparent; }
[data-theme="dark"] :is(.modal, dialog, .analysis-dialog, .popover-panel, .stock-autocomplete-dropdown) {
  background: var(--dk-surface);
  color: var(--dk-ink);
  border-color: var(--dk-line);
  box-shadow: 0 24px 64px rgba(0, 0, 0, .55);
}
[data-theme="dark"] :is(.modal, dialog, .analysis-dialog)::backdrop { background: var(--dk-backdrop); }
[data-theme="dark"] .chart-tooltip { background: var(--dk-surface-3); color: var(--dk-ink); border-color: var(--dk-line); }
[data-theme="dark"] .toast { box-shadow: 0 12px 32px rgba(0, 0, 0, .6); border: 1px solid var(--dk-line-strong); }

/* 7. Forms */
[data-theme="dark"] :is(input:not([type="checkbox"]):not([type="radio"]):not([type="range"]), select, textarea) {
  background-color: var(--dk-sunken);
  color: var(--dk-ink);
  border-color: var(--dk-line-strong);
}
[data-theme="dark"] :is(input, textarea)::placeholder { color: var(--dk-faint); }
[data-theme="dark"] :is(input[type="checkbox"], input[type="radio"], input[type="range"]) { accent-color: var(--dk-accent); }

/* 8. Tables and lists */
[data-theme="dark"] :is(.data-table th, .data-table tfoot td) { background: transparent; color: var(--dk-muted); border-color: var(--dk-line); }
[data-theme="dark"] .data-table td { border-color: var(--dk-line-soft); }
[data-theme="dark"] .data-table tbody tr:hover { background: var(--dk-surface); }
[data-theme="dark"] .data-table tbody tr.selected { background: var(--dk-accent-soft); }
[data-theme="dark"] :is(.client-cell, .client-cell span, .mcc-name) { color: var(--dk-ink); }

/* 9. Status, badges, pills */
[data-theme="dark"] :is(.badge, .broker-chip, .stat-pill) { background: var(--dk-surface-3); color: var(--dk-ink); }
[data-theme="dark"] .badge-green { background: var(--dk-pos-soft); color: var(--dk-pos); }
[data-theme="dark"] .badge-amber { background: var(--dk-warn-soft); color: var(--dk-warn); }
[data-theme="dark"] .segmented { background: var(--dk-sunken); border-color: var(--dk-line); }
[data-theme="dark"] .segmented :is(button, a) { color: var(--dk-muted); }
[data-theme="dark"] .segmented :is([aria-selected="true"], .selected) { background: var(--dk-surface-3); color: var(--dk-ink); box-shadow: none; }
[data-theme="dark"] code { background: var(--dk-surface-3); color: var(--dk-ink); }

/* 10. Charts drawn with CSS/SVG */
[data-theme="dark"] .chart-empty {
  background: repeating-linear-gradient(0deg, transparent, transparent 44px, var(--dk-line-soft) 45px, transparent 46px);
}
[data-theme="dark"] .legend-dot { background: var(--dk-accent); }
[data-theme="dark"] .donut-track { stroke: var(--dk-surface-3); }
[data-theme="dark"] #lw-chart-loading { background: var(--dk-overlay); color: var(--dk-muted); }

/* 11. Brand marks, avatars, overlays and toasts */
[data-theme="dark"] .brand .brand-mark,
[data-theme="dark"] .portal-header .brand-mark { background: #542d49; color: #ede3eb; }
[data-theme="dark"] .portal-avatar { color: var(--dk-on-accent); }
[data-theme="dark"] :is(.mobile-scrim, .portal-mobile-scrim) { background: var(--dk-backdrop); }
[data-theme="dark"] .dropzone:focus-visible { outline-color: rgba(222, 180, 209, .45); }
[data-theme="dark"] #toast-container > div { border: 1px solid var(--dk-line-strong); box-shadow: 0 12px 32px rgba(0, 0, 0, .6); }
[data-theme="dark"] .theme-choice input:checked + span { background: var(--dk-accent-fill); color: var(--dk-on-accent); }

/* 12. Brand story */
[data-theme="dark"] .brand-story summary { color: var(--dk-accent); }

/* 13. Theme toggle icon state */
[data-theme="dark"] .theme-toggle .theme-sun { display: none; }
[data-theme="dark"] .theme-toggle .theme-moon { display: inline-flex; }

/* 14. Print always uses the light colours */
@media print {
  [data-theme="dark"] {
    color-scheme: light;
    --dk-bg: initial; --dk-surface: initial; --dk-surface-2: initial; --dk-surface-3: initial; --dk-sunken: initial;
    --dk-ink: initial; --dk-ink-2: initial; --dk-muted: initial; --dk-faint: initial;
    --dk-line-soft: initial; --dk-line: initial; --dk-line-strong: initial; --dk-overlay: initial;
    --dk-accent: initial; --dk-accent-strong: initial; --dk-accent-fill: initial; --dk-accent-fill-hover: initial; --dk-accent-soft: initial; --dk-accent-line: initial; --dk-on-accent: initial;
    --dk-pos: initial; --dk-pos-soft: initial; --dk-pos-line: initial; --dk-on-pos: initial;
    --dk-neg: initial; --dk-neg-soft: initial; --dk-neg-line: initial; --dk-on-neg: initial;
    --dk-warn: initial; --dk-warn-soft: initial; --dk-warn-line: initial; --dk-on-warn: initial;
    --dk-info: initial; --dk-info-soft: initial; --dk-info-line: initial; --dk-on-info: initial;
    --dk-backdrop: initial; --dk-chart-bg: initial; --dk-chart-up: initial; --dk-chart-down: initial;
    --dk-chart-up-volume: initial; --dk-chart-down-volume: initial; --dk-chart-grid: initial; --dk-chart-text: initial; --dk-chart-crosshair: initial;
    --bg: #f8f6f0; --card: #fff; --surface: #fff; --ink: #202529; --text: #202529; --muted: #565f62; --subtle: #565f62;
    --line: #dcd8cf; --border: #dcd8cf; --green: #542d49; --green-dark: #402238; --mint: #ede3eb; --lime: #ede3eb;
    --positive: #236146; --negative: #913e42; --amber: #906527; --sidebar: #29232b;
  }
}
````

### A3. Finalise `style.css` (`/tmp/style_finalize.py`)

Run `python /tmp/style_finalize.py .` **after** the codemod. It deletes everything from `/* Phase 4: Website-wide dark theme tokens */` to the end of `style.css` (the dark rules now live in `theme-dark.css`), keeps that block's five light rules, and adds the `.sr-only`, `.check-row` and `.theme-choice` utilities used by Settings.

````python
"""Phase A3: delete the old dark block from style.css, keep its light rules, add shared utilities."""
import sys
from pathlib import Path

path = Path(sys.argv[1]) / "portal" / "static" / "style.css"
text = path.read_text(encoding="utf-8")
marker = "/* Phase 4: Website-wide dark theme tokens */"
head, found, _ = text.partition(marker)
if not found:
    sys.exit("Marker not found: style.css was already finalised or edited by hand.")
utilities = '''/* Shared utilities and the Appearance control */
.sr-only { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0; }
.check-row { display: flex; align-items: center; gap: 10px; min-height: 44px; font-weight: 600; }
.check-row input { width: 18px; height: 18px; accent-color: var(--green); }
.theme-choice { display: inline-flex; flex-wrap: wrap; gap: 4px; margin: 4px 0 0; padding: 4px; border: 1px solid var(--line); border-radius: 999px; }
.theme-choice label { position: relative; }
.theme-choice input { position: absolute; opacity: 0; inset: 0; margin: 0; cursor: pointer; }
.theme-choice span { display: inline-flex; align-items: center; min-height: 36px; padding: 6px 14px; border-radius: 999px; color: var(--muted); font-weight: 600; }
.theme-choice input:checked + span { background: var(--green-dark); color: #fff; }
.theme-choice input:focus-visible + span { outline: 3px solid var(--green); outline-offset: 2px; }

'''
keep = '''/* Theme control footprint (light rules kept from the former dark block) */
.theme-toggle {
  flex: 0 0 36px;
  width: 36px;
  height: 36px;
  padding: 0;
  display: inline-grid;
  place-items: center;
}
.theme-toggle span { display: inline-flex; }
.theme-toggle .theme-moon { display: none; }
.topbar-right > * { flex-shrink: 0; }
.topbar-date, .private-label { white-space: nowrap; }
'''
path.write_text(head + utilities + keep, encoding="utf-8")
print("style.css finalised")
````

### A4. Theme controller

**Target:** `portal/static/theme.js`  
Replace the whole file. Features: Light, Dark and System preference (`localStorage` key `av_theme_preference`, unchanged); live System tracking; `theme-color` meta sync; cookie `av_theme` for server rendering; `themechange` events; `window.AVTheme.set()`; `window.themeColor()`, `window.chartThemeOptions()` and `window.chartPalette()`, whose light values equal today's colours. Controls: any `[data-theme-toggle]` button flips light and dark. Any `input[data-theme-option]` radio sets light, dark or system.

````javascript
(function () {
  const root = document.documentElement;
  const KEY = "av_theme_preference";
  const COOKIE = "av_theme";
  const THEME_COLOR = { light: "#29232b", dark: "#211e22" };
  const CHOICES = ["light", "dark", "system"];
  const media = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
  let preference = "light";
  try {
    preference = localStorage.getItem(KEY) || preference;
  } catch (_) {
    // Storage can be unavailable; the choice then lasts for this page only.
  }
  if (!CHOICES.includes(preference)) preference = "light";

  function resolved() {
    return preference === "dark" || (preference === "system" && media && media.matches) ? "dark" : "light";
  }

  function writeCookie() {
    const secure = location.protocol === "https:" ? "; Secure" : "";
    document.cookie = `${COOKIE}=${preference}; Path=/; Max-Age=31536000; SameSite=Lax${secure}`;
  }

  function apply(notify) {
    const theme = resolved();
    root.dataset.theme = theme;
    root.dataset.themePreference = preference;
    document.querySelectorAll('meta[name="theme-color"]:not([media])').forEach((meta) => {
      meta.setAttribute("content", THEME_COLOR[theme]);
    });
    if (notify) window.dispatchEvent(new CustomEvent("themechange", { detail: { theme, preference } }));
  }

  function syncControls() {
    const theme = resolved();
    document.querySelectorAll("[data-theme-toggle]").forEach((button) => {
      const label = theme === "dark" ? "Switch to light theme" : "Switch to dark theme";
      button.setAttribute("aria-pressed", String(theme === "dark"));
      button.setAttribute("aria-label", label);
      button.title = label;
    });
    document.querySelectorAll("[data-theme-option]").forEach((input) => {
      input.checked = input.value === preference;
    });
  }

  function setPreference(next) {
    if (!CHOICES.includes(next)) return;
    preference = next;
    try {
      localStorage.setItem(KEY, next);
    } catch (_) {
      // The current page has already switched.
    }
    writeCookie();
    apply(true);
    syncControls();
  }

  apply(false);
  if (!document.cookie.split("; ").includes(`${COOKIE}=${preference}`)) writeCookie();
  if (media) {
    const onChange = () => {
      if (preference !== "system") return;
      apply(true);
      syncControls();
    };
    if (media.addEventListener) media.addEventListener("change", onChange);
    else if (media.addListener) media.addListener(onChange);
  }

  // Colour helpers for canvas and chart libraries, which cannot read var().
  // Light mode leaves --dk-* undefined, so each helper returns today's light colour.
  window.themeColor = function (name, fallback) {
    return getComputedStyle(root).getPropertyValue(name).trim() || fallback;
  };
  window.chartThemeOptions = function () {
    const c = window.themeColor;
    const line = c("--dk-chart-grid", c("--line", "#dcd8cf"));
    return {
      layout: {
        background: { type: "solid", color: c("--dk-chart-bg", c("--card", "#ffffff")) },
        textColor: c("--dk-chart-text", c("--ink", "#202529")),
      },
      grid: { vertLines: { color: line }, horzLines: { color: line } },
      rightPriceScale: { borderColor: c("--dk-line", c("--line", "#dcd8cf")) },
      timeScale: { borderColor: c("--dk-line", c("--line", "#dcd8cf")) },
      crosshair: {
        vertLine: { color: c("--dk-chart-crosshair", "#4e7054"), labelBackgroundColor: c("--dk-surface-3", "#284a32") },
        horzLine: { color: c("--dk-chart-crosshair", "#4e7054"), labelBackgroundColor: c("--dk-surface-3", "#284a32") },
      },
    };
  };
  window.chartPalette = function () {
    const c = window.themeColor;
    return {
      up: c("--dk-chart-up", "#236146"),
      down: c("--dk-chart-down", "#913e42"),
      upVolume: c("--dk-chart-up-volume", "rgba(30, 151, 82, 0.35)"),
      downVolume: c("--dk-chart-down-volume", "rgba(211, 47, 47, 0.35)"),
      target: c("--dk-pos", "#2e7d32"),
      legendValue: c("--dk-ink", "#222"),
    };
  };
  window.AVTheme = { get preference() { return preference; }, get theme() { return resolved(); }, set: setPreference };

  document.addEventListener("DOMContentLoaded", () => {
    apply(false);
    syncControls();
    document.querySelectorAll("[data-theme-toggle]").forEach((button) => button.addEventListener("click", () => {
      setPreference(resolved() === "dark" ? "light" : "dark");
    }));
    document.querySelectorAll("[data-theme-option]").forEach((input) => input.addEventListener("change", () => {
      if (input.checked) setPreference(input.value);
    }));
  });
})();
````

### A5. Chart patch (`/tmp/chart_patch.py`)

Run `python /tmp/chart_patch.py .` **after** the codemod. It asserts each exact snippet exists, then patches `charts.html` and `portal.html`: candle colours from `chartPalette()`, volume colours, legend values, target lines, range buttons (`var(--dk-…, #light)`) and a `themechange` handler that recolours candles, volume and target lines without reloading. If an assertion fails, the template changed. Apply the same intent by hand.

````python
"""Exact chart-script edits for charts.html and portal.html (dark theme, light unchanged)."""
import sys
from pathlib import Path

root = Path(sys.argv[1]) / "portal" / "templates"

CANDLE_OLD = """      upColor: "#236146",
      downColor: "#913e42",
      borderUpColor: "#236146",
      borderDownColor: "#913e42",
      wickUpColor: "#236146",
      wickDownColor: "#913e42\""""
CANDLE_NEW = """      upColor: window.chartPalette().up,
      downColor: window.chartPalette().down,
      borderUpColor: window.chartPalette().up,
      borderDownColor: window.chartPalette().down,
      wickUpColor: window.chartPalette().up,
      wickDownColor: window.chartPalette().down"""

COMMON = [
    ('color: "#8bc34a",', "color: window.chartPalette().upVolume,"),
    ('const changeColor = isPos ? "#236146" : "#913e42";',
     'const palette = window.chartPalette();\n    const changeColor = isPos ? palette.up : palette.down;'),
    ('<strong style="color:#222;">', '<strong style="color:${palette.legendValue};">'),
    ('color: c.close >= c.open ? "rgba(30, 151, 82, 0.35)" : "rgba(211, 47, 47, 0.35)"',
     'color: c.close >= c.open ? window.chartPalette().upVolume : window.chartPalette().downVolume'),
    ("color: '#2e7d32',", "color: window.chartPalette().target,"),
    ('b.style.background = "#fff";', 'b.style.background = "var(--dk-surface, #fff)";'),
    ('b.style.borderColor = "#d4ded2";', 'b.style.borderColor = "var(--dk-line, #d4ded2)";'),
    ('this.style.background = "#285933";', 'this.style.background = "var(--dk-pos, #285933)";'),
    ('this.style.color = "#fff";', 'this.style.color = "var(--dk-on-pos, #fff)";'),
    ('this.style.borderColor = "#285933";', 'this.style.borderColor = "var(--dk-pos, #285933)";'),
]

PAGES = {
    "charts.html": {
        "listener_old": """    window.addEventListener("themechange", function() {
      if (lwChart) lwChart.applyOptions(window.chartThemeOptions());
    });""",
        "listener_new": """    window.addEventListener("themechange", function() {
      if (lwChart) lwChart.applyOptions(window.chartThemeOptions());
      const palette = window.chartPalette();
      if (candleSeries) candleSeries.applyOptions({ upColor: palette.up, downColor: palette.down, borderUpColor: palette.up, borderDownColor: palette.down, wickUpColor: palette.up, wickDownColor: palette.down });
      if (volumeSeries && currentCandles.length) volumeSeries.setData(currentCandles.map(c => ({ time: c.time, value: c.volume || 0, color: c.close >= c.open ? palette.upVolume : palette.downVolume })));
      targetLines.forEach(line => line.applyOptions({ color: palette.target }));
    });""",
    },
    "portal.html": {
        "listener_old": """    window.addEventListener("themechange", function() {
      if (portalLwChart) portalLwChart.applyOptions(window.chartThemeOptions());
    });""",
        "listener_new": """    window.addEventListener("themechange", function() {
      if (portalLwChart) portalLwChart.applyOptions(window.chartThemeOptions());
      const palette = window.chartPalette();
      if (portalCandleSeries) portalCandleSeries.applyOptions({ upColor: palette.up, downColor: palette.down, borderUpColor: palette.up, borderDownColor: palette.down, wickUpColor: palette.up, wickDownColor: palette.down });
      if (portalVolumeSeries && portalCurrentCandles.length) portalVolumeSeries.setData(portalCurrentCandles.map(c => ({ time: c.time, value: c.volume || 0, color: c.close >= c.open ? palette.upVolume : palette.downVolume })));
      portalActivePriceLines.forEach(line => line.applyOptions({ color: palette.target }));
    });""",
    },
}

for name, page in PAGES.items():
    path = root / name
    text = path.read_text(encoding="utf-8")
    assert text.count(CANDLE_OLD) == 1, (name, "candles")
    text = text.replace(CANDLE_OLD, CANDLE_NEW)
    assert text.count(page["listener_old"]) == 1, (name, "listener")
    text = text.replace(page["listener_old"], page["listener_new"])
    for old, new in COMMON:
        count = text.count(old)
        assert count >= 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")
    print(name, "patched")
````

### A6. `base.html`

Changes: cookie-driven `data-theme` and status-bar style, `theme-color` meta placed **before** `theme.js`, `theme.js?v=4`, `theme-dark.css` link, and `{% block app_footer %}` replacing the always-on footer. Phase 2 adds the footer back on the Overview.

Apply from the repository root: `patch -p1 --dry-run < file.diff`, then without `--dry-run`. If a hunk fails, edit by hand using the context lines.

````diff
--- a/portal/templates/base.html
+++ b/portal/templates/base.html
@@ -1,15 +1,16 @@
 {% from "_macros.html" import icon, brand, brand_story, csrf with context %}
 <!doctype html>
-<html lang="en">
+{% set theme_pref = request.cookies.get('av_theme', 'light') %}
+<html lang="en"{% if theme_pref == 'dark' %} data-theme="dark"{% endif %}>
 
 <head>
   <meta charset="utf-8">
-  <script src="{{ url_for('static', filename='theme.js', v=3) }}"></script>
+  <meta name="theme-color" content="{{ '#211e22' if theme_pref == 'dark' else '#29232b' }}">
+  <script src="{{ url_for('static', filename='theme.js', v=4) }}"></script>
   <meta name="viewport" content="width=device-width, initial-scale=1">
-  <meta name="theme-color" content="#29232b">
   <meta name="apple-mobile-web-app-capable" content="yes">
   <meta name="mobile-web-app-capable" content="yes">
-  <meta name="apple-mobile-web-app-status-bar-style" content="default">
+  <meta name="apple-mobile-web-app-status-bar-style" content="{{ 'black' if theme_pref == 'dark' else 'default' }}">
   <meta name="csrf-token" content="{{ csrf_token() }}">
   <meta name="description"
     content="{{ og_description | default('A clear view of your trades, your clients and every commission earned.') }}">
@@ -40,6 +41,7 @@
   <link rel="preload" href="{{ url_for('static', filename='fonts/manrope-latin.woff2') }}" as="font" type="font/woff2"
     crossorigin>
   <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}?v=20261208-2">
+  <link rel="stylesheet" href="{{ url_for('static', filename='theme-dark.css') }}?v=1">
   <script nonce="{{ g.csp_nonce }}">
     window.__STOCK_SUGGESTIONS__ = {{ (all_stock_suggestions | default ([])) | tojson }};
   </script>
@@ -123,7 +125,7 @@
     <main id="main" class="main-content">
       {% block flashes %}{% include "_flashes.html" %}{% endblock %}
       {% block content %}{% endblock %}
-      <footer class="app-footer">{{ brand_story() }}</footer>
+      {% block app_footer %}{% endblock %}
     </main>
   </div>
   <dialog class="modal modal-sm" id="close-trade-dialog">
````

### A7. `settings.html`

Adds two sections before "Stock Names & Aliases": **Research stories** (the `analysis_client_access` checkbox, saved with the form) and **Appearance** (Light, Dark and Match device radios). The radios use `form="theme-choice-none"` on purpose, so they are not posted with the settings form, and `theme.js` handles them.

Apply from the repository root: `patch -p1 --dry-run < file.diff`, then without `--dry-run`. If a hunk fails, edit by hand using the context lines.

````diff
--- a/portal/templates/settings.html
+++ b/portal/templates/settings.html
@@ -36,6 +36,19 @@
       <details style="margin-bottom:16px"><summary style="cursor:pointer;font-size:0.85em;color:var(--text-secondary);list-style:none;display:flex;align-items:center;gap:6px">{{ icon('chevron-right', 12) }} Show full token link</summary><div class="copy-field" style="margin-top:10px"><input readonly value="{{ upload_url }}" id="portal-url"><button class="btn" type="button" data-copy="portal-url">{{ icon('copy', 15) }}Copy</button></div><span class="field-hint" style="font-size:0.8em">Full link with security token. Anyone with this link can submit trades without seeing your ledger.</span></details>
       <label class="field">Extra upload code <span class="optional">Optional</span><input name="upload_code" value="{{ s.upload_code }}" maxlength="100" placeholder="An extra code to share with your clients" autocomplete="off"><span class="field-hint">Clients must enter this code before scanning or submitting. Leave blank to use the private link alone.</span></label>
     </section>
+    <section class="card card-pad" id="research-stories">
+      <div class="settings-heading"><span class="settings-glyph">{{ icon('book', 20) }}</span><div><h2>Research stories</h2><p>Published stories can appear in every client portal.</p></div></div>
+      <label class="check-row"><input type="checkbox" name="analysis_client_access" value="on" {{ 'checked' if s.analysis_client_access == 'on' }}><span>Let signed-in clients read published research stories</span></label>
+      <p class="field-hint">Clients see published stories, their own vocabulary and their own research requests. Drafts, sample scenario numbers and admin controls stay private.</p>
+    </section>
+    <section class="card card-pad" id="appearance">
+      <div class="settings-heading"><span class="settings-glyph">{{ icon('sun', 20) }}</span><div><h2>Appearance</h2><p>Saved on this device.</p></div></div>
+      <fieldset class="theme-choice"><legend class="sr-only">Theme</legend>
+        <label><input type="radio" name="theme_choice" value="light" data-theme-option form="theme-choice-none"><span>Light</span></label>
+        <label><input type="radio" name="theme_choice" value="dark" data-theme-option form="theme-choice-none"><span>Dark</span></label>
+        <label><input type="radio" name="theme_choice" value="system" data-theme-option form="theme-choice-none"><span>Match device</span></label>
+      </fieldset>
+    </section>
     <section class="card card-pad" id="stock-aliases">
       <div class="settings-heading">
         <span class="settings-glyph">{{ icon('trend', 20) }}</span>
````

### A8. `web.py`

Saves `analysis_client_access` (`on`/`off`) in the Settings POST, loads it for the Settings page, and adds a context processor that exposes `analysis_client_access` to client pages for the portal sidebar link.

Apply from the repository root: `patch -p1 --dry-run < file.diff`, then without `--dry-run`. If a hunk fails, edit by hand using the context lines.

````diff
--- a/portal/backend/web.py
+++ b/portal/backend/web.py
@@ -2031,6 +2031,12 @@
     app.jinja_env.globals["csrf_token"] = csrf_token
 
     @app.context_processor
+    def inject_analysis_access():
+        if session.get("client_id") and not g.get("error_response"):
+            return {"analysis_client_access": setting("analysis_client_access", "off") == "on"}
+        return {}
+
+    @app.context_processor
     def inject_admin_context():
         if session.get("admin") and not g.get("error_response"):
             return {"active_clients": get_db().execute(
@@ -4344,6 +4350,7 @@
                 "upload_code": text(request.form.get("upload_code"), "Upload code", limit=128),
                 "currency": text(request.form.get("currency"), "Currency", limit=12, required=True),
                 "business_name": text(request.form.get("business_name"), "Business name", limit=120),
+                "analysis_client_access": "on" if request.form.get("analysis_client_access") == "on" else "off",
             }
             new_password = request.form.get("new_password", "")
             if new_password:
@@ -4362,7 +4369,7 @@
                 session["_csrf"] = secrets.token_urlsafe(32)
             flash("Settings saved.", "success")
             return redirect(url_for("settings_page"))
-        keys = ("default_commission_type", "default_commission_rate", "upload_code", "currency", "business_name")
+        keys = ("default_commission_type", "default_commission_rate", "upload_code", "currency", "business_name", "analysis_client_access")
         legacy_count = get_db().execute(
             "SELECT COUNT(*) AS total FROM trades WHERE commission_type_snapshot IS NULL"
         ).fetchone()["total"]
````

### A9a. `dashboard.html` (Phase 2)

Imports `brand_story` and renders it in the `app_footer` block. This is the only admin page with the note.

Apply from the repository root: `patch -p1 --dry-run < file.diff`, then without `--dry-run`. If a hunk fails, edit by hand using the context lines.

````diff
--- a/portal/templates/dashboard.html
+++ b/portal/templates/dashboard.html
@@ -1,5 +1,5 @@
 {% extends "base.html" %}
-{% from "_macros.html" import icon, avatar, pnl, empty_state with context %}
+{% from "_macros.html" import icon, avatar, pnl, empty_state, brand_story with context %}
 {% block title %}Overview{% endblock %}
 {% block content %}
 <div class="page-heading">
@@ -208,6 +208,7 @@
   </div>
 </dialog>
 {% endblock %}
+{% block app_footer %}<footer class="app-footer">{{ brand_story() }}</footer>{% endblock %}
 {% block scripts %}
 <script id="dashboard-data" type="application/json">{{ {'chart': chart, 'currency': currency|default('₹'), 'totals': {'commission': total.commission, 'pnl': total.pnl}}|tojson }}</script>
 <script src="{{ url_for('static', filename='dashboard.js') }}?v=20261208-2" defer></script>
````

### A9b. `portal.html` (Phase 2)

Moves `brand_story()` from the bottom of `<main>` (shown under every tab) to the end of the Overview tab panel, and adds the **Learn · Research stories** sidebar link, shown only when `analysis_client_access` is true. The chart edits in this file come from §A5, not from this diff.

Apply from the repository root: `patch -p1 --dry-run < file.diff`, then without `--dry-run`. If a hunk fails, edit by hand using the context lines.

````diff
--- a/portal/templates/portal.html
+++ b/portal/templates/portal.html
@@ -58,6 +58,13 @@
       </button>
     </nav>
 
+    {% if analysis_client_access %}
+    <p class="nav-label">Learn</p>
+    <nav class="portal-sidebar-nav">
+      <a class="portal-nav-btn" href="{{ url_for('analysis.analysis_index') }}"><span class="btn-left">{{ icon('book', 16) }} <span>Research stories</span></span></a>
+    </nav>
+    {% endif %}
+
     <div class="portal-sidebar-bottom" style="margin-top: auto; padding-top: 16px; border-top: 1px solid rgba(255,255,255,0.1);">
       <button type="button" class="portal-sidebar-action-btn" data-dialog="update-password-dialog">
         {{ icon('lock', 14) }} <span>Change Password</span>
@@ -314,6 +321,7 @@
             {% endif %}
           </section>
 
+          <footer class="portal-brand-footer">{{ brand_story() }}</footer>
         </div> <!-- Close portal-tab-overview -->
 
         <!-- ===== TAB 2: CURRENT HOLDINGS ===== -->
@@ -1412,7 +1420,6 @@
         profits. Real-time market valuations and portfolio ledger metrics are for private tracking purposes only.
       </div>
     </footer>
-    {{ brand_story() }}
   </main>
   </div> <!-- Close .portal-app-shell -->
 </div> <!-- Close .client-portal-wrapper -->
````

