# Appendix C: Quality assurance

These tools run on your machine only. Never seed or test against the real `commission.db`. Do not add Playwright to the requirements files.

## C1. Sample data

```bash
mkdir -p /tmp/av-qa/uploads
cp commission.db /tmp/av-qa/qa.db
.venv/bin/python /tmp/qa_seed.py /tmp/av-qa/qa.db        # 4 clients (login riya / ClientPass123), 16 trades, payments, funds, prices, targets, an alert, a pending submission
cp /tmp/av-qa/qa.db /tmp/av-qa/qa-before.db
```

If `commission.db` already contains these sample clients, start from an empty copy. Delete `/tmp/av-qa/qa.db` and let the app create a new database on first run, then set the admin password with `ADMIN_PASSWORD`.

## C2. Two servers for comparison

```bash
# BEFORE: the untouched copy made in Phase 0
cd /tmp/av-before && PYTHONDONTWRITEBYTECODE=1 AWS_LAMBDA_FUNCTION_NAME=off \
  COMMISSION_DB=/tmp/av-qa/qa-before.db COMMISSION_UPLOAD_DIR=/tmp/av-qa/uploads \
  ADMIN_PASSWORD=AdminPass12345 PORT=5077 <repo>/.venv/bin/python app.py
# AFTER: your working tree
PYTHONDONTWRITEBYTECODE=1 AWS_LAMBDA_FUNCTION_NAME=off COMMISSION_DB=/tmp/av-qa/qa.db \
  COMMISSION_UPLOAD_DIR=/tmp/av-qa/uploads ADMIN_PASSWORD=AdminPass12345 PORT=5078 .venv/bin/python app.py
```

`AWS_LAMBDA_FUNCTION_NAME=off` stops the background price scheduler so values do not move between runs. Restart a server after any template change.

### C1a. `qa_seed.py` (save as `/tmp/qa_seed.py`)


````python
import sqlite3, random
from werkzeug.security import generate_password_hash
import sys
db = sqlite3.connect(sys.argv[1])  # path to a COPY of commission.db, never the real file
c = db.cursor()
pw = generate_password_hash("ClientPass123")
clients = [
  ("Riya Sharma", "9810000001", "riya@example.com", "profit_pct", 15, 250000, pw, "riya"),
  ("Arjun Mehta", "9810000002", "arjun@example.com", "profit_pct", 20, 500000, None, None),
  ("Kavita Iyer", "9810000003", None, "turnover_pct", 0.5, 150000, None, None),
  ("Neeraj Bansal Chaudhary", "9810000004", None, "profit_pct", 30, 1200000, None, None),
]
for n, ph, em, ct, cr, pa, ph_, un in clients:
    c.execute("INSERT INTO clients(name,phone,email,commission_type,commission_rate,portfolio_amount,password_hash,username,password_changed,active) VALUES (?,?,?,?,?,?,?,?,?,1)",
              (n, ph, em, ct, cr, pa, ph_, un, 1 if un else 0))
ids = [r[0] for r in c.execute("select id from clients order by id")]
R, A, K, N = ids
trades = [
 # client, stock, qty, buy, sell, buy_date, sell_date, notes
 (R,"RELIANCE",20,2410,2588,"2026-06-12","2026-07-20",None),
 (R,"INFY",35,1492,1431,"2026-07-03","2026-08-14","Stopped out below support"),
 (R,"BLS POLYMERS",400,268,309,"2026-08-01","2026-10-02",None),
 (R,"TECHNOCRAFT VENTURES",120,512,None,"2026-10-21",None,None),
 (R,"HDFCBANK",30,1610,None,"2026-11-11",None,None),
 (A,"TCS",15,3880,4122,"2026-06-02","2026-09-09",None),
 (A,"TATAMOTORS",150,742,701,"2026-08-19","2026-09-30",None),
 (A,"BLS POLYMERS",800,281,None,"2026-09-15",None,"Long-term position"),
 (A,"RELIANCE",40,2522,2705,"2026-10-01","2026-11-25",None),
 (K,"INFY",50,1410,1532,"2026-07-22","2026-10-27",None),
 (K,"HDFCBANK",60,1550,1688,"2026-09-03","2026-11-18",None),
 (K,"TECHNOCRAFT VENTURES",200,498,None,"2026-11-02",None,None),
 (N,"TATAMOTORS",1000,688,812,"2026-06-20","2026-08-29",None),
 (N,"TCS",80,4010,3895,"2026-09-12","2026-11-04",None),
 (N,"RELIANCE",300,2490,None,"2026-11-20",None,None),
 (N,"BLS POLYMERS",2500,274,322,"2026-07-07","2026-11-30",None),
]
for cl, st, q, b, s, bd, sd, nt in trades:
    c.execute("INSERT INTO trades(client_id,stock,quantity,buy_price,sell_price,buy_date,sell_date,notes,source,created_at) VALUES (?,?,?,?,?,?,?,?, 'manual', ?)",
              (cl, st, q, b, s, bd, sd, nt, (sd or bd) + " 10:30:00"))
for cl, amt, d, m in [(R,4200,"2026-08-01","UPI"),(A,6000,"2026-09-20","Bank transfer"),(K,2500,"2026-11-01","UPI"),(N,25000,"2026-09-05","Bank transfer"),(N,10000,"2026-12-02","Cash")]:
    c.execute("INSERT INTO payments(client_id,amount,paid_on,mode) VALUES (?,?,?,?)", (cl, amt, d, m))
for cl, amt, d in [(R,250000,"2026-06-01"),(A,500000,"2026-06-01"),(K,150000,"2026-07-01"),(N,1200000,"2026-06-15"),(R,-20000,"2026-10-15")]:
    c.execute("INSERT INTO funds(client_id,amount,added_on,notes) VALUES (?,?,?,?)", (cl, amt, d, "Initial capital" if amt>0 else "Withdrawal"))
c.execute("INSERT INTO client_shares(client_id,stock,quantity,buy_price) VALUES (?,?,?,?)", (R,"ITC",200,412))
prices = [("RELIANCE",2731.4,2702.1),("INFY",1544.2,1561.0),("TCS",4011.5,3990.0),("BLS POLYMERS",318.6,312.2),("TECHNOCRAFT VENTURES",571.2,566.0),("HDFCBANK",1702.3,1695.5),("TATAMOTORS",760.1,771.4),("ITC",436.8,433.0)]
for st, cp, pc in prices:
    c.execute("INSERT INTO stock_prices(stock,current_price,previous_close,change,change_pct,updated_at) VALUES (?,?,?,?,?, '2026-12-08 05:40:00')",
              (st, cp, pc, round(cp-pc,2), round((cp-pc)/pc*100,2)))
for st, lab, tp, nt in [("BLS POLYMERS","T1",345,"Near prior high"),("BLS POLYMERS","T2",380,"Measured move"),("TECHNOCRAFT VENTURES","T1",640,None),("RELIANCE","T1",2950,None)]:
    c.execute("INSERT INTO stock_price_targets(stock,label,target_price,notes) VALUES (?,?,?,?)", (st, lab, tp, nt))
c.execute("INSERT INTO client_alerts(client_id,action,stock,price,target_price,stop_loss,message,active) VALUES (NULL,'BUY','TECHNOCRAFT VENTURES',571,640,540,'Order book visibility improving; add on dips.',1)")
c.execute("INSERT INTO uploads(client_name,client_id,platform,ocr_text,trade_count,review_status,review_rows,submitted_phone,created_at) VALUES ('Kavita Iyer',?, 'groww','BUY 10 INFY',1,'pending','[]','9810000003','2026-12-07 18:20:00')", (K,))
db.commit()
print("seeded", len(trades), "trades for", len(ids), "clients")
````

### C3. Dark audit (`/tmp/qa_dark_audit.py`)

Run: `QA_BASE=http://127.0.0.1:5078 QA_OUT=/tmp/av-qa/out QA_THEMES=dark .venv/bin/python /tmp/qa_dark_audit.py`.
It visits 30 page types at 1440 px and 390 px, saves full-page screenshots and JSON under `QA_OUT`, prints one line per page and ends with `DARK SUMMARY: N contrast failures, M unexpected light surfaces`. **Pass = 0 and 0 (exit code 0).** The off-screen skip link and the intended accent fills (`#c995bb`, `#deb4d1`, `#9cd6bc`, `#f3b2a6`, `#dec17f`) are excluded automatically. The deliberate not-found page (`/clients/9999`) logs a 404 console error by design. The submission link and a signed payment link are read from Settings and a client page, so no tokens are hard-coded. Run with `QA_THEMES=light,dark` to also capture light screenshots for a visual review.

````python
"""Dark/light UI audit: contrast, light islands, mobile overflow, tap targets and console errors.

Usage: QA_BASE=http://127.0.0.1:5050 QA_OUT=/tmp/qa QA_THEMES=dark python qa_dark_audit.py
Needs: pip install playwright (local only) and Google Chrome, or `python -m playwright install chromium` with QA_CHANNEL="".
Sign-in uses ADMIN_PASSWORD from QA_ADMIN_PASSWORD and the seeded client riya / ClientPass123.
"""
import json, os, re, sys, time
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

ROOT = Path(os.environ.get("QA_OUT", "/tmp/av-qa"))
SHOTS = ROOT / "shots"; SHOTS.mkdir(parents=True, exist_ok=True)
OUT = ROOT / "audit"; OUT.mkdir(parents=True, exist_ok=True)
BASE = os.environ.get("QA_BASE", "http://127.0.0.1:5050")
ADMIN_PASSWORD = os.environ.get("QA_ADMIN_PASSWORD", "AdminPass12345")
CHANNEL = os.environ.get("QA_CHANNEL", "chrome") or None

ADMIN_PAGES = [
    ("dashboard", "/"), ("trades", "/trades"), ("trade_new", "/trades/new"), ("holdings", "/holdings"),
    ("charts", "/charts"), ("charts_bls", "/charts?stock=BLS%20POLYMERS"), ("clients", "/clients"),
    ("client_detail", "/clients/1"), ("payments", "/payments"), ("uploads", "/uploads"), ("scan", "/admin/scan"),
    ("settings", "/settings"), ("alerts", "/alerts"), ("todays", "/todays-trade"), ("analysis", "/analysis"),
    ("analysis_bls", "/analysis/eq_bls_polymers"), ("analysis_tech", "/analysis/eq_technocraft_ventures"),
    ("analysis_gold", "/analysis/cmd_mcx_gold"), ("glossary", "/analysis/glossary"), ("error404", "/clients/9999"),
]
PORTAL_TABS = ["portal-tab-overview", "portal-tab-holdings", "portal-tab-trades", "portal-tab-charts",
               "portal-tab-advisory", "portal-tab-todays-trade"]
VIEWPORTS = {
    "desktop": dict(viewport={"width": 1440, "height": 900}, device_scale_factor=1),
    "mobile": dict(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True,
                   user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"),
}

AUDIT_JS = r"""
(theme) => {
  const cv = document.createElement('canvas').getContext('2d');
  const parse = (s) => {
    if (!s || s === 'transparent') return [0,0,0,0];
    cv.fillStyle = '#000'; cv.fillStyle = s; const v = cv.fillStyle;
    if (v[0] === '#') return [parseInt(v.slice(1,3),16), parseInt(v.slice(3,5),16), parseInt(v.slice(5,7),16), 1];
    const m = v.match(/rgba?\(([^)]+)\)/); if (!m) return [0,0,0,0];
    const p = m[1].split(',').map(x => parseFloat(x)); return [p[0],p[1],p[2], p.length > 3 ? p[3] : 1];
  };
  const lum = ([r,g,b]) => { const f = c => { c/=255; return c <= .03928 ? c/12.92 : Math.pow((c+.055)/1.055, 2.4); }; return .2126*f(r)+.7152*f(g)+.0722*f(b); };
  const ratio = (a,b) => { const l1 = lum(a), l2 = lum(b); return (Math.max(l1,l2)+.05)/(Math.min(l1,l2)+.05); };
  const over = (top, bottom) => { const a = top[3]; return [top[0]*a+bottom[0]*(1-a), top[1]*a+bottom[1]*(1-a), top[2]*a+bottom[2]*(1-a), 1]; };
  const sel = (el) => { let s = el.tagName.toLowerCase(); if (el.id) s += '#' + el.id; const c = (el.getAttribute('class')||'').trim().split(/\s+/).filter(Boolean).slice(0,3); if (c.length) s += '.' + c.join('.'); const p = el.parentElement; let ps = ''; if (p) { ps = p.tagName.toLowerCase(); const pc = (p.getAttribute('class')||'').trim().split(/\s+/).filter(Boolean).slice(0,2); if (pc.length) ps += '.' + pc.join('.'); } return ps + ' > ' + s; };
  const visible = (el) => { const r = el.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return false; const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.display === 'none' || parseFloat(cs.opacity) === 0) return false; if (el.closest('[hidden],[aria-hidden="true"] *')) return false; return true; };
  const effBg = (el) => {
    const stack = []; let n = el; let img = false;
    while (n && n.nodeType === 1) { const cs = getComputedStyle(n); if (cs.backgroundImage && cs.backgroundImage !== 'none' && !cs.backgroundImage.startsWith('url(')) img = img || cs.backgroundImage.slice(0,60); stack.push(parse(cs.backgroundColor)); n = n.parentElement; }
    let c = [255,255,255,1];
    for (let i = stack.length - 1; i >= 0; i--) { if (stack[i][3] > 0) c = over(stack[i], c); }
    return {c, img};
  };
  const res = {contrast: [], contrastPairs: {}, islands: [], overflow: [], tapSmall: [], tapUnder44: 0, tinyText: 0, tinyTextSamples: [], inlineColorStyles: 0};
  const all = document.body.querySelectorAll('*');
  for (const el of all) {
    if (['SCRIPT','STYLE','NOSCRIPT','svg','path','OPTION'].includes(el.tagName)) continue;
    const st = el.getAttribute('style'); if (st && /(#[0-9a-f]{3,8}\b|rgba?\(|\bwhite\b)/i.test(st)) res.inlineColorStyles++;
    const hasText = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 0);
    if (!visible(el)) continue;
    const cs = getComputedStyle(el);
    if (cs.filter && cs.filter.includes('blur')) continue;
    if (hasText) {
      const fg = parse(cs.color); const {c: bg, img} = effBg(el);
      const fgc = fg[3] < 1 ? over(fg, bg) : fg;
      const r = ratio(fgc, bg); const fs = parseFloat(cs.fontSize); const bold = parseInt(cs.fontWeight) >= 700;
      const large = fs >= 24 || (fs >= 18.66 && bold); const need = large ? 3 : 4.5;
      if (r < need && !img) {
        const txt = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join(' ').slice(0, 50);
        res.contrast.push({sel: sel(el), txt, fg: cs.color, bg: `rgb(${bg.slice(0,3).map(Math.round).join(',')})`, ratio: +r.toFixed(2), fs});
        const key = cs.color + ' on ' + `rgb(${bg.slice(0,3).map(Math.round).join(',')})`; res.contrastPairs[key] = (res.contrastPairs[key]||0) + 1;
      }
      if (fs < 11.5) { res.tinyText++; if (res.tinyTextSamples.length < 12) res.tinyTextSamples.push(sel(el) + ' ' + fs + 'px'); }
    }
    if (theme === 'dark') {
      const b = parse(cs.backgroundColor); const r = el.getBoundingClientRect();
      if (b[3] > .5 && lum(b) > .35 && r.width * r.height > 500) res.islands.push({sel: sel(el), bg: cs.backgroundColor, w: Math.round(r.width), h: Math.round(r.height)});
    }
    if (window.innerWidth < 600) {
      const r = el.getBoundingClientRect();
      if (r.right > window.innerWidth + 2 || r.left < -2) {
        let p = el.parentElement, clipped = false;
        while (p && p !== document.body) { const pcs = getComputedStyle(p); if (['auto','scroll','hidden','clip'].includes(pcs.overflowX)) { clipped = true; break; } p = p.parentElement; }
        if (!clipped && !el.closest('dialog:not([open])')) res.overflow.push({sel: sel(el), left: Math.round(r.left), right: Math.round(r.right)});
      }
      if (el.matches('a,button,input:not([type=hidden]),select,summary,[role=tab],[role=button]')) {
        const r2 = el.getBoundingClientRect();
        const inlineLink = el.tagName === 'A' && el.closest('p,li') && cs.display === 'inline';
        if (!inlineLink) { if (r2.width < 24 || r2.height < 24) { if (res.tapSmall.length < 25) res.tapSmall.push(sel(el) + ` ${Math.round(r2.width)}x${Math.round(r2.height)}`); } else if (r2.width < 44 || r2.height < 44) res.tapUnder44++; }
      }
    }
  }
  res.contrast.sort((a,b) => a.ratio - b.ratio);
  res.contrastCount = res.contrast.length; res.contrast = res.contrast.slice(0, 40);
  const seen = new Set(); res.islands = res.islands.filter(i => { const k = i.sel + i.bg; if (seen.has(k)) return false; seen.add(k); return true; }); res.islandCount = res.islands.length; res.islands = res.islands.slice(0, 40);
  const seenO = new Set(); res.overflow = res.overflow.filter(i => { if (seenO.has(i.sel)) return false; seenO.add(i.sel); return true; }); res.overflowCount = res.overflow.length; res.overflow = res.overflow.slice(0, 25);
  res.docScrollWidth = document.documentElement.scrollWidth; res.innerWidth = window.innerWidth;
  res.bodyBg = getComputedStyle(document.body).backgroundColor; res.themeAttr = document.documentElement.dataset.theme;
  res.metaThemeColor = (document.querySelector('meta[name=theme-color]')||{}).content;
  res.pageHeight = document.documentElement.scrollHeight;
  res.footerBrandStory = !!document.querySelector('.brand-story');
  return res;
}
"""


def audit(page, name, theme, vp, errors, shot=True):
    page.wait_for_timeout(1400)
    data = page.evaluate(AUDIT_JS, theme)
    data["errors"] = list(errors)
    errors.clear()
    data["url"] = page.url
    (OUT / f"{name}__{theme}__{vp}.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
    if shot:
        page.screenshot(path=str(SHOTS / f"{name}__{theme}__{vp}.png"), full_page=True)
    print(f"{name:16s} {theme:5s} {vp:7s} contrast={data['contrastCount']:3d} islands={data.get('islandCount',0):3d} "
          f"overflow={data.get('overflowCount',0):3d} scrollW={data['docScrollWidth']} tap<24={len(data['tapSmall'])} errs={len(data['errors'])}", flush=True)


def make_ctx(browser, vp, theme, storage=None):
    ctx = browser.new_context(storage_state=storage, **VIEWPORTS[vp])
    ctx.add_init_script(f"try{{localStorage.setItem('av_theme_preference','{theme}')}}catch(e){{}}")
    return ctx


def watch(page, errors):
    page.on("console", lambda m: errors.append(("console", m.text[:200])) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(("pageerror", str(e)[:200])))


def main():
    only = sys.argv[1:]  # optional filters
    with sync_playwright() as p:
        browser = p.chromium.launch(channel=CHANNEL, headless=True)
        # admin login once
        ctx = browser.new_context()
        pg = ctx.new_page(); pg.goto(BASE + "/login#admin"); pg.fill("#admin-password", ADMIN_PASSWORD)
        pg.click("#admin-view button[type=submit]"); pg.wait_for_load_state("load")
        admin_state = ctx.storage_state(); html = pg.goto(BASE + "/clients/1") and pg.content()
        m = re.search(r"/pay/[A-Za-z0-9._~-]+", html); pay_path = m.group(0) if m else None
        pg.goto(BASE + "/settings")
        submit_path = urlsplit(pg.input_value("#portal-url")).path if pg.locator("#portal-url").count() else None
        ctx.close()
        ctx = browser.new_context(); pg = ctx.new_page(); pg.goto(BASE + "/login")
        pg.fill("#client-identifier", "riya"); pg.fill("#client-password", "ClientPass123")
        pg.click("#client-view button[type=submit]"); pg.wait_for_load_state("load")
        client_state = ctx.storage_state(); ctx.close()
        print("pay path:", pay_path, flush=True)
        public = [("login", "/login"), ("login_admin", "/login#admin")]
        if submit_path:
            public.append(("submit", submit_path))
        if pay_path:
            public.append(("pay", pay_path))
        for theme in os.environ.get("QA_THEMES", "light,dark").split(","):
            for vp in ("desktop", "mobile"):
                errors = []
                ctx = make_ctx(browser, vp, theme, admin_state); page = ctx.new_page(); watch(page, errors)
                for name, path in ADMIN_PAGES:
                    if only and name not in only: continue
                    try:
                        page.goto(BASE + path, wait_until="load", timeout=30000); audit(page, name, theme, vp, errors)
                    except Exception as e:
                        print("FAIL", name, theme, vp, e, flush=True)
                ctx.close()
                ctx = make_ctx(browser, vp, theme, client_state); page = ctx.new_page(); watch(page, errors)
                if not only or "portal" in only:
                    try:
                        page.goto(BASE + "/portal", wait_until="load", timeout=30000)
                        page.wait_for_timeout(800)
                        page.screenshot(path=str(SHOTS / f"portal_popup__{theme}__{vp}.png"), full_page=False)
                        page.evaluate("document.getElementById('popup-advisory-dialog')?.close()")
                        for tab in PORTAL_TABS:
                            page.evaluate(f"document.querySelector('[data-tab=\"{tab}\"]')?.click()")
                            page.evaluate("document.getElementById('portal-sidebar')?.classList.remove('open'); document.documentElement.classList.remove('drawer-open')")
                            audit(page, "portal_" + tab.replace("portal-tab-", ""), theme, vp, errors)
                    except Exception as e:
                        print("FAIL portal", theme, vp, e, flush=True)
                ctx.close()
                ctx = make_ctx(browser, vp, theme, None); page = ctx.new_page(); watch(page, errors)
                for name, path in public:
                    if only and name not in only: continue
                    try:
                        page.goto(BASE + path, wait_until="load", timeout=30000); audit(page, name, theme, vp, errors)
                    except Exception as e:
                        print("FAIL", name, theme, vp, e, flush=True)
                ctx.close()
        browser.close()


ACCENT_FILLS = {"rgb(201, 149, 187)", "rgb(222, 180, 209)", "rgb(156, 214, 188)", "rgb(243, 178, 166)", "rgb(222, 193, 127)"}


def summarise():
    failures, islands = [], []
    for path in sorted(OUT.glob("*__dark__*.json")):
        data = json.loads(path.read_text())
        page = path.name.split("__")[0]
        failures += [(page, c["sel"], c["fg"], c["bg"], c["ratio"]) for c in data["contrast"] if "skip-link" not in c["sel"]]
        islands += [(page, i["sel"], i["bg"]) for i in data["islands"]
                    if "skip-link" not in i["sel"] and i["bg"] not in ACCENT_FILLS]
    print(f"\nDARK SUMMARY: {len(failures)} contrast failures, {len(islands)} unexpected light surfaces")
    for row in failures[:40] + islands[:40]:
        print("  ", row)
    return 1 if failures or islands else 0


if __name__ == "__main__":
    main()
    sys.exit(summarise() if "dark" in os.environ.get("QA_THEMES", "light,dark") else 0)
````

### C4. Light-mode equivalence (`/tmp/qa_light_equivalence.py`)

Run: `QA_BEFORE=http://127.0.0.1:5077 QA_AFTER=http://127.0.0.1:5078 .venv/bin/python /tmp/qa_light_equivalence.py`.
It compares the computed colours (text, background, borders, outline, shadow, fill, stroke) of every element on every admin page, portal tab, both sign-in views, the client submission link and a signed payment link (read from Settings and a client page, so no tokens are hard-coded), in light mode, at both widths. **Pass = `TOTAL DIFFS 0`, or only `SPAN.ticker-pulse box-shadow` lines** (a pulse animation captured at different moments). Settings and Analysis pages are excluded, because both change by design. Footer elements are ignored, because Phase 2 moves them on purpose. Any other difference means a light colour changed. Find the element in the output and restore its original colour as the `var()` fallback.

````python
"""Light-mode equivalence: compares computed colours of every element between two running copies.

Usage: QA_BEFORE=http://127.0.0.1:5077 QA_AFTER=http://127.0.0.1:5078 python qa_light_equivalence.py
Run BEFORE from an untouched checkout and AFTER from your working tree, both on copies of the same seeded DB,
both with AWS_LAMBDA_FUNCTION_NAME=off so the price scheduler cannot change numbers between runs.
Pass: TOTAL DIFFS is 0, or only `.ticker-pulse` box-shadow lines (an animation captured mid-frame).
"""
import os, re, sys
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

A, B = os.environ.get("QA_BEFORE", "http://127.0.0.1:5077"), os.environ.get("QA_AFTER", "http://127.0.0.1:5078")
ADMIN_PASSWORD = os.environ.get("QA_ADMIN_PASSWORD", "AdminPass12345")
CHANNEL = os.environ.get("QA_CHANNEL", "chrome") or None
PAGES = ["/", "/trades", "/trades/new", "/holdings", "/charts", "/charts?stock=BLS%20POLYMERS", "/clients", "/clients/1",
         "/payments", "/uploads", "/admin/scan", "/alerts", "/todays-trade", "/clients/9999"]  # analysis + settings change by design
PORTAL_TABS = ["portal-tab-overview", "portal-tab-holdings", "portal-tab-trades", "portal-tab-charts",
               "portal-tab-advisory", "portal-tab-todays-trade"]
PROPS = ["color", "background-color", "background-image", "border-top-color", "border-right-color",
         "border-bottom-color", "border-left-color", "outline-color", "box-shadow", "fill", "stroke", "text-decoration-color"]
# Elements of the intentionally moved brand-story footer are ignored on both sides.
SNAP = """(props) => [...document.querySelectorAll('body *')].filter(e => !['SCRIPT','STYLE'].includes(e.tagName) && !e.closest('.app-footer, .brand-story, .portal-brand-footer')).map(e => {
  const cs = getComputedStyle(e); const o = {t: e.tagName, c: (e.getAttribute('class')||'').slice(0,40)};
  for (const p of props) o[p] = cs.getPropertyValue(p); return o; })"""
VP = {"desktop": dict(viewport={"width": 1440, "height": 900}),
      "mobile": dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)}


def public_paths(b, base, state):
    """The submission link and a signed payment link, read from the admin pages (no hard-coded tokens)."""
    c = b.new_context(storage_state=state); p = c.new_page()
    p.goto(base + "/settings"); paths = [urlsplit(p.input_value("#portal-url")).path] if p.locator("#portal-url").count() else []
    p.goto(base + "/clients/1"); m = re.search(r"/pay/[A-Za-z0-9._~-]+", p.content())
    c.close()
    return paths + ([m.group(0)] if m else [])


def login(b, base, kind):
    c = b.new_context(); p = c.new_page()
    if kind == "admin":
        p.goto(base + "/login#admin"); p.fill("#admin-password", ADMIN_PASSWORD); p.click("#admin-view button[type=submit]")
    else:
        p.goto(base + "/login"); p.fill("#client-identifier", "riya"); p.fill("#client-password", "ClientPass123"); p.click("#client-view button[type=submit]")
    p.wait_for_load_state("load"); st = c.storage_state(); c.close(); return st


def snap(b, base, state, vp, path, tab=None):
    c = b.new_context(storage_state=state, **VP[vp]); c.add_init_script("localStorage.setItem('av_theme_preference','light')")
    p = c.new_page(); p.goto(base + path, wait_until="load"); p.wait_for_timeout(900)
    if tab:
        p.evaluate("document.getElementById('popup-advisory-dialog')?.close()")
        p.evaluate(f"document.querySelector('[data-tab=\"{tab}\"]')?.click()"); p.wait_for_timeout(300)
    # Chart pages fetch candles asynchronously: wait until the loading badge is hidden (or 10 s pass).
    try:
        p.wait_for_function("""() => [...document.querySelectorAll('#lw-chart-loading, #portal-lw-chart-loading')]
            .every(el => !el.getClientRects().length || getComputedStyle(el).display === 'none')""", timeout=10000)
        p.wait_for_timeout(300)
    except Exception:
        pass
    data = p.evaluate(SNAP, PROPS); c.close(); return data


with sync_playwright() as pw:
    b = pw.chromium.launch(channel=CHANNEL, headless=True)
    states = {base: (login(b, base, "admin"), login(b, base, "client"), None) for base in (A, B)}
    total_diff = 0
    jobs = [(path, 0, None) for path in PAGES] + [("/portal", 1, t) for t in PORTAL_TABS] + [("/login", 2, None), ("/login#admin", 2, None)]
    jobs += [(path, 2, None) for path in public_paths(b, A, states[A][0])]
    for vp in ("desktop", "mobile"):
        for path, si, tab in jobs:
            da = snap(b, A, states[A][si], vp, path, tab); db = snap(b, B, states[B][si], vp, path, tab)
            diffs = []
            if len(da) != len(db):
                diffs.append(f"element count {len(da)} vs {len(db)}")
            for i, (x, y) in enumerate(zip(da, db)):
                for prop in PROPS:
                    if x[prop] != y[prop]:
                        diffs.append(f"{x['t']}.{x['c']} {prop}: {x[prop][:60]} -> {y[prop][:60]}")
            total_diff += len(diffs)
            print(f"{vp:7s} {path:32s} {tab or '':24s} elements={len(da):5d} diffs={len(diffs)}", flush=True)
            for d in diffs[:6]:
                print("     ", d)
    print("TOTAL DIFFS", total_diff)
    b.close()
````

## C5. Manual checklist (390 px phone and 1440 px desktop)

Check each item in **light**, **dark** and **Match device** (toggle the OS appearance while the page is open).

**Shell and theme**
- [ ] Theme toggle in the admin top bar, portal top bar and reader top bar flips immediately. Choice persists after reload and navigation.
- [ ] Settings → Appearance shows the current choice. Match device follows an OS switch without reloading.
- [ ] No flash of light colours when loading any page in dark mode.
- [ ] Admin drawer and portal drawer: readable in dark, active item visible, scrim darkens the page, Escape closes.
- [ ] Android Chrome: the address bar turns dark in dark mode. Installed app (if available): title or status bar matches after relaunch.

**Admin pages (dark)**
- [ ] Overview: primary "Add trade" button is clearly visible, the mismatch banner is a dark red tint, client and stock names are readable, the chart and donut read correctly, and the footer shows "Why Alder & Vane?".
- [ ] Trade ledger on a phone: trade cards are dark surfaces, P&L is green or red and readable, expanded details are readable, and there is no footer note.
- [ ] Holdings, Clients, Client detail (menu, mismatch section, commission agreement, credentials), Payments, Pop-up Trades (acknowledgement panel), Today's Trade, Submissions, Scanner, Settings and Trade form all have no white panels and readable text.
- [ ] Charts: stock list, active row tint, range buttons, OHLC legend values readable, candles green and red, target lines visible. Toggling the theme recolours everything without reloading.
- [ ] Dialogs (Close position, Send pop-up trade, Confirm, Share link) are dark with readable fields and buttons.
- [ ] Client submission wizard (open the share link from Settings): step pills, name and phone fields, screenshot step, trade-entry table, the consent bar and "Send my trades" are readable in dark at both widths.

**Client portal (dark)**
- [ ] Top bar shows the client's name. Holding cards, the advisory breakdown, "Total Commission Owed", the account card and the disclaimer heading are readable.
- [ ] Pop-up advisory alert: stock name, price boxes and the "Acknowledge" button are readable.
- [ ] Stock Charts tab: as admin Charts. The "Why Alder & Vane?" note appears only on the Overview tab.

**Research stories (both themes)**
- [ ] Library: three cards with sparklines, stats and progress after reading. Request form works.
- [ ] Each story: hero stats and chart (event dots for BLS and Technocraft), chapter rail (desktop) and sticky chips (phone) highlight the current chapter, all charts draw, the P/E and lot sliders update, term chips open the lesson dialog (bottom sheet on phone) with calculator and concept check, "Save to my vocabulary" works, and "Next ·" links jump to the next chapter.
- [ ] Short-history notes appear for BLS. The gold chart shows the proxy note.
- [ ] Admin only: "Refresh market data" works and "Sample scenario model" opens and shows an SVG chart (`#forecast-chart-container svg`, not a canvas). Neither appears for clients.
- [ ] Client with the switch off gets 403. With it on: sidebar link, reader shell, no admin controls.
- [ ] Print preview of a story: light colours, no rail or chips, chapters readable.

**Regression**
- [ ] Sign in and out (admin and client), add and close a trade, record a payment, upload or review flow, Excel export, privacy toggle and alert acknowledgement all work as before.
