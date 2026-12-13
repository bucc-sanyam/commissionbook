(function () {
  "use strict";
  const dataNode = document.getElementById("story-data");
  const root = document.querySelector(".story");
  if (!dataNode || !root) return;
  const data = JSON.parse(dataNode.textContent);
  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const NS = "http://www.w3.org/2000/svg";
  const charts = [];

  function cssVar(el, name, fallback) {
    const value = getComputedStyle(el).getPropertyValue(name).trim();
    return value || fallback;
  }
  function colors() {
    const doc = document.documentElement;
    return {
      ink: cssVar(root, "--ink", "#202529"),
      muted: cssVar(root, "--muted", "#565f62"),
      line: cssVar(root, "--line", "#dcd8cf"),
      bg: cssVar(root, "--bg", "#f8f6f0"),
      accent: cssVar(root, "--s-accent", "#542d49"),
      pos: cssVar(root, "--s-pos", "#236146"),
      neg: cssVar(root, "--s-neg", "#913e42"),
      warn: cssVar(root, "--s-warn", "#906527"),
      up: cssVar(doc, "--dk-chart-up", "#236146"),
      down: cssVar(doc, "--dk-chart-down", "#913e42"),
      grid: cssVar(doc, "--dk-chart-grid", "#ece8df"),
    };
  }
  function alpha(color, a) {
    const ctx = document.createElement("canvas").getContext("2d");
    ctx.fillStyle = color;
    const hex = ctx.fillStyle;
    if (hex.startsWith("#")) {
      const n = parseInt(hex.slice(1), 16);
      return `rgba(${n >> 16}, ${(n >> 8) & 255}, ${n & 255}, ${a})`;
    }
    return hex.replace(/rgba?\(([^)]+)\)/, (_, p) => `rgba(${p.split(",").slice(0, 3).join(",")}, ${a})`);
  }
  const currencyFormat = (currency) => {
    const code = String(currency || "INR").toUpperCase();
    return {
      sym: { INR: "₹", USD: "$", EUR: "€", GBP: "£" }[code] || `${code} `,
      locale: code === "INR" ? "en-IN" : "en-US",
    };
  };
  const fmtCr = (v) => `₹${Number(v).toLocaleString("en-IN")} cr`;
  const fmtPct = (v) => `${Number(v).toFixed(1)}%`;
  const fmtMoney = (v, currency = "INR") => {
    const { sym, locale } = currencyFormat(currency);
    return `${sym}${Number(v).toLocaleString(locale, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  };

  // ---------- SVG charts for reviewed annual figures ----------
  function node(tag, attrs, text) {
    const el = document.createElementNS(NS, tag);
    Object.entries(attrs || {}).forEach(([k, v]) => el.setAttribute(k, String(v)));
    if (text !== undefined) el.textContent = text;
    return el;
  }
  function shortYear(label, width) { return width < 460 ? label.replace(/^FY20/, "FY") : label; }

  function drawOutlook() {
    const el = document.getElementById("story-outlook-chart");
    const outlook = data.outlook;
    if (!el || !outlook?.available) return;
    const history = data.market.series.close.slice(-21);
    const width = Math.max(el.clientWidth, 260), height = 300;
    const left = 60, right = width - 12, top = 24, bottom = height - 38;
    const split = left + (right - left) * .43;
    const values = [...history, ...outlook.bands.flatMap((b) => [b.low, b.high])];
    const low = Math.min(...values), high = Math.max(...values);
    const padding = (high - low) * .12 || 1;
    const y = (v) => bottom - (v - low + padding) / (high - low + 2 * padding) * (bottom - top);
    const c = colors();
    const svg = node("svg", { viewBox: `0 0 ${width} ${height}`, "aria-hidden": "true" });
    const { sym: curSym, locale: curLocale } = currencyFormat(data.market && data.market.currency);
    for (let i = 0; i <= 4; i++) {
      const value = low + (high - low) * i / 4;
      svg.append(node("line", { x1: left, x2: right, y1: y(value), y2: y(value), class: "grid" }));
      svg.append(node("text", { x: left - 7, y: y(value) + 4, "text-anchor": "end" },
        `${curSym}${value.toLocaleString(curLocale, { maximumFractionDigits: 0 })}`));
    }
    for (const band of outlook.bands) {
      const color = { bull: c.pos, base: c.accent, bear: c.neg }[band.case];
      const selected = band.case === outlook.leaning;
      const bound = (end) => Array.from({ length: outlook.horizon + 1 }, (_, day) => {
        const fraction = day / outlook.horizon;
        return [split + (right - split) * fraction,
          y(outlook.anchor * Math.exp(Math.log(end / outlook.anchor) * Math.sqrt(fraction)))];
      });
      const upper = bound(band.high), lower = bound(band.low);
      svg.append(node("polygon", {
        points: [...upper, ...lower.slice().reverse()].map((p) => p.join(",")).join(" "),
        fill: color, "fill-opacity": selected ? .3 : .12, "data-scenario": band.case,
      }));
      for (const points of [upper, lower]) svg.append(node("polyline", {
        points: points.map((p) => p.join(",")).join(" "), fill: "none", stroke: color,
        "stroke-width": selected ? 2.5 : 1.5, "stroke-dasharray": selected ? "none" : "4 4",
      }));
      svg.append(node("text", { x: right - 5, y: y((band.low + band.high) / 2) + 4,
        "text-anchor": "end", class: "value-label" }, band.label + (selected ? " *" : "")));
    }
    svg.append(node("polyline", {
      points: history.map((v, i) => `${left + (split - left) * i / (history.length - 1)},${y(v)}`).join(" "),
      fill: "none", stroke: c.ink, "stroke-width": 2.5,
    }));
    svg.append(node("line", { x1: split, x2: split, y1: top, y2: bottom,
      stroke: c.muted, "stroke-dasharray": "3 4" }));
    svg.append(node("circle", { cx: split, cy: y(outlook.anchor), r: 4, fill: c.ink }));
    svg.append(node("text", { x: left, y: height - 12 }, "Recent"));
    svg.append(node("text", { x: split, y: height - 12, "text-anchor": "middle" }, "Last close"));
    svg.append(node("text", { x: right, y: height - 12, "text-anchor": "end" }, `+${outlook.horizon} sessions`));
    el.replaceChildren(svg);
  }

  function barChart(el, labels, series, opts) {
    const width = Math.max(el.clientWidth, 260), height = opts.height || 220;
    const top = 24, bottom = opts.wrapLabels ? 42 : 30, left = 4, right = 4;
    const all = series.flatMap((s) => s.values);
    const max = Math.max(0, ...all), min = Math.min(0, ...all);
    const span = (max - min) || 1;
    const y = (v) => top + (max - v) / span * (height - top - bottom);
    const svg = node("svg", { viewBox: `0 0 ${width} ${height}`, "aria-hidden": "true" });
    const slot = (width - left - right) / labels.length;
    const group = Math.min(series.length > 1 ? 64 : 46, slot * 0.62);
    const bw = group / series.length;
    svg.append(node("line", { x1: left, x2: width - right, y1: y(0), y2: y(0), class: "zero" }));
    labels.forEach((label, i) => {
      const cx = left + slot * (i + 0.5);
      series.forEach((s, j) => {
        const v = s.values[i];
        const x = cx - group / 2 + j * bw;
        const y0 = y(Math.max(v, 0));
        const h = Math.max(Math.abs(y(v) - y(0)), 1.5);
        const cls = s.className(v, i, labels.length);
        svg.append(node("rect", { x: x + 1, y: y0, width: Math.max(bw - 2, 2), height: h, rx: 3, class: cls }));
        if (opts.labels !== false && (series.length === 1 || width > 420)) {
          const ty = v >= 0 ? y0 - 6 : y(v) + 13;
          svg.append(node("text", { x: x + bw / 2, y: ty, "text-anchor": "middle", class: "value-label" }, opts.format(v)));
        }
      });
      if (opts.wrapLabels) {
        const maxCh = Math.max(10, Math.floor((slot - 8) / 6.4));
        const lines = wrapLines(label, maxCh, 2);
        const lblNode = node("text", { x: cx, y: height - (lines.length > 1 ? 22 : 10), "text-anchor": "middle" });
        lines.forEach((ln, li) => lblNode.append(node("tspan", { x: cx, dy: li === 0 ? 0 : 13 }, ln)));
        svg.append(lblNode);
      } else {
        svg.append(node("text", { x: cx, y: height - 8, "text-anchor": "middle" }, shortYear(label, width)));
      }
    });
    el.replaceChildren(svg);
  }

  function wrapLines(text, maxChars, maxLines) {
    const words = String(text || "").trim().split(/\s+/);
    const lines = [];
    let cur = "";
    for (const w of words) {
      const cand = cur ? `${cur} ${w}` : w;
      if (cand.length <= maxChars || !cur) {
        cur = cand;
      } else {
        lines.push(cur);
        cur = w;
        if (lines.length >= maxLines - 1) break;
      }
    }
    if (cur && lines.length < maxLines) lines.push(cur);
    const used = lines.join(" ").length;
    if (lines.length === maxLines && words.join(" ").length > used + 1) {
      lines[maxLines - 1] = lines[maxLines - 1].slice(0, Math.max(3, maxChars - 1)) + "…";
    }
    return lines;
  }

  function lineChart(el, labels, values, opts) {
    const points = values.map((value, i) => ({value, label: labels[i]}))
      .filter(point => Number.isFinite(point.value));
    if (!points.length) return;
    const width = Math.max(el.clientWidth, 260);
    const height = opts.height;
    const low = Math.min(...points.map(point => point.value));
    const high = Math.max(...points.map(point => point.value));
    const span = high - low || 1;
    const svg = node("svg", {viewBox: `0 0 ${width} ${height}`, "aria-hidden": "true"});
    points.forEach((point, i) => {
      point.x = points.length === 1 ? width / 2 : 27 + i * (width - 54) / (points.length - 1);
      point.y = height - 33 - (point.value - low) * (height - 63) / span;
    });
    svg.append(node("polyline", {points: points.map(point => `${point.x},${point.y}`).join(" "),
      fill: "none", stroke: "var(--s-accent)", "stroke-width": 2}));
    for (const point of points) {
      svg.append(node("circle", {cx: point.x, cy: point.y, r: 3, fill: "var(--s-accent)"}));
      svg.append(node("text", {x: point.x, y: point.y - 8, "text-anchor": "middle", class: "value-label"}, opts.format(point.value)));
      svg.append(node("text", {x: point.x, y: height - 8, "text-anchor": "middle"}, shortYear(point.label, width)));
    }
    el.replaceChildren(svg);
  }

  function formatHbarValue(value, unit) {
    const n = Number(value);
    if (unit === "₹ Cr") return `₹${n.toLocaleString("en-IN")} Cr`;
    if (unit === "% of net fresh" || unit === "%") return `${n.toFixed(1)}%`;
    const suffix = !unit || unit === "tonnes" ? " t" : ` ${unit}`;
    return `${value}${suffix}`;
  }

  function hbarChart(el, rows, unit) {
    const width = Math.max(el.clientWidth, 260);
    const stacked = width < 480 || rows.some(([l]) => String(l).length > 26);
    const formatted = rows.map(([label, value]) => ({
      label: String(label || ""),
      valText: formatHbarValue(value, unit),
      value: Number(value),
    }));
    const maxValChars = Math.max(8, ...formatted.map((r) => r.valText.length));
    const valueW = Math.max(72, Math.ceil(maxValChars * 7.2) + 18);
    const labelW = stacked ? 0 : 210;
    const max = Math.max(...formatted.map((r) => r.value)) || 1;
    const lineChars = Math.max(24, Math.floor((width - 8) / 6.6));
    let curY = 4;
    const layout = formatted.map((r) => {
      const lines = stacked ? wrapLines(r.label, lineChars, 2) : [r.label];
      const topPad = stacked ? lines.length * 14 + 4 : 8;
      const barH = stacked ? 18 : 22;
      const item = { ...r, lines, y: curY, barY: curY + topPad, barH };
      curY += topPad + barH + (stacked ? 14 : 16);
      return item;
    });
    const svg = node("svg", { viewBox: `0 0 ${width} ${curY + 4}`, "aria-hidden": "true" });
    layout.forEach((item, i) => {
      const barW = Math.max((width - labelW - valueW) * item.value / max, 2);
      if (stacked) {
        const lbl = node("text", { x: 0, y: item.y + 13 });
        item.lines.forEach((ln, li) => lbl.append(node("tspan", { x: 0, dy: li === 0 ? 0 : 14 }, ln)));
        svg.append(lbl);
      } else {
        svg.append(node("text", { x: 0, y: item.y + 22 }, item.label));
      }
      svg.append(node("rect", { x: labelW, y: item.barY, width: barW, height: item.barH, rx: 3, class: "hbar" + (i === 0 ? " is-first" : "") }));
      svg.append(node("text", { x: labelW + barW + 8, y: item.barY + (stacked ? 13 : 16), class: "value-label" }, item.valText));
    });
    el.replaceChildren(svg);
  }

  function drawFundamentals() {
    if (data.demand) document.querySelectorAll('[data-chart="demand"]').forEach((el) => hbarChart(el, data.demand.rows, data.demand.unit));
    if (data.objects) document.querySelectorAll('[data-chart="objects"]').forEach((el) => hbarChart(el, data.objects.rows, data.objects.unit));
    if (data.ipo_ownership && data.ipo_ownership.groups && data.ipo_ownership.groups.length) {
      const own = data.ipo_ownership;
      document.querySelectorAll('[data-chart="ipo_ownership"]').forEach((el) => {
        barChart(el, own.groups, [
          { values: own.series[0].values, className: () => "bar" },
          { values: own.series[1].values, className: () => "bar is-last" },
        ], { format: (v) => v.toFixed(1) + "%", height: 224, wrapLabels: true });
      });
    }
    if (data.shareholding && data.shareholding.quarters && data.shareholding.quarters.length) {
      const qs = data.shareholding.quarters;
      document.querySelectorAll('[data-chart="shareholding"]').forEach((el) => {
        barChart(el, qs.map((q) => q.quarter), [
          { values: qs.map((q) => q.promoters_pct), className: () => "bar" },
          { values: qs.map((q) => q.retail_pct), className: () => "bar is-last" },
        ], { format: (v) => v.toFixed(1) + "%", height: 200 });
      });
    }
    if (data.divergence && data.divergence.rows) {
      const avail = data.divergence.rows.filter((r) => r.status === "ok");
      document.querySelectorAll('[data-chart="divergence"]').forEach((el) => {
        if (!avail.length) {
          el.innerHTML = '<p class="story-summary-note">No multi-year price history available yet for chart comparison.</p>';
          return;
        }
        barChart(el, avail.map((r) => r.horizon), [
          { values: avail.map((r) => r.sales_growth_pct), className: () => "bar" },
          { values: avail.map((r) => r.profit_growth_pct), className: () => "bar is-pos" },
          { values: avail.map((r) => r.price_change_pct), className: () => "bar is-last" },
        ], { format: (v) => v.toFixed(1) + "%", height: 200 });
      });
    }
    const f = data.fundamentals;
    if (!f) return;
    document.querySelectorAll("[data-chart]").forEach((el) => {
      const kind = el.dataset.chart;
      if (kind === "sales") {
        barChart(el, f.years, [{ values: f.sales, className: (v, i, n) => "bar" + (i === n - 1 ? " is-last" : "") }], { format: fmtCr });
      } else if (kind === "profit") {
        barChart(el, f.years, [{ values: f.net_profit, className: (v, i, n) => "bar" + (i === n - 1 ? " is-last" : "") }], { format: fmtCr, height: 200 });
      } else if (kind === "margin") {
        lineChart(el, f.years, f.operating_margin_pct, { format: fmtPct, height: 200 });
      } else if (kind === "cash") {
        barChart(el, f.years, [
          { values: f.net_profit, className: () => "bar-profit" },
          { values: f.operating_cash_flow, className: (v) => "bar-cash" + (v < 0 ? " is-negative" : "") },
        ], { format: (v) => `${v < 0 ? "−" : ""}₹${Math.abs(v)}`, height: 240 });
      }
    });
  }

  // ---------- Price charts (TradingView Lightweight Charts) ----------
  const LW = window.LightweightCharts;
  const istDate = (t) => new Date((t + 19800) * 1000).toISOString().slice(0, 10);

  function baseOptions(c, interactive) {
    return {
      autoSize: true,
      layout: { background: { type: "solid", color: c.bg }, textColor: c.muted, fontFamily: getComputedStyle(document.body).fontFamily, fontSize: 11 },
      grid: { vertLines: { visible: false }, horzLines: { color: alpha(c.line, 0.6) } },
      rightPriceScale: { borderVisible: false },
      timeScale: { borderVisible: false, fixLeftEdge: true, fixRightEdge: true },
      crosshair: { mode: LW.CrosshairMode.Magnet, vertLine: { color: c.muted, labelBackgroundColor: c.accent }, horzLine: { color: c.muted, labelBackgroundColor: c.accent } },
      handleScroll: interactive, handleScale: interactive,
    };
  }

  function drawPriceCharts() {
    while (charts.length) charts.pop().remove();
    const m = data.market;
    if (!LW || !m || !m.series || !m.series.time.length) return;
    const c = colors();
    const s = m.series;

    const heroEl = document.getElementById("story-hero-chart");
    if (heroEl) {
      const hero = LW.createChart(heroEl, baseOptions(c, false));
      const line = hero.addBaselineSeries({
        baseValue: { type: "price", price: m.first.close }, lineWidth: 2, priceLineVisible: false,
        topLineColor: c.pos, topFillColor1: alpha(c.pos, 0.28), topFillColor2: alpha(c.pos, 0.03),
        bottomLineColor: c.neg, bottomFillColor1: alpha(c.neg, 0.03), bottomFillColor2: alpha(c.neg, 0.28),
      });
      line.setData(s.time.map((t, i) => ({ time: t, value: s.close[i] })));
      hero.timeScale().fitContent();
      charts.push(hero);
    }

    const techEl = document.getElementById("story-tech-chart");
    const rsiEl = document.getElementById("story-rsi-chart");
    const tm = data.tech_market || m;
    const ts = tm && tm.series;
    if (techEl && ts && ts.time && ts.time.length) {
      const tech = LW.createChart(techEl, baseOptions(c, true));
      const candles = tech.addCandlestickSeries({
        upColor: c.up, downColor: c.down, borderUpColor: c.up, borderDownColor: c.down, wickUpColor: c.up, wickDownColor: c.down,
        priceLineVisible: false,
      });
      candles.setData(ts.time.map((t, i) => ({ time: t, open: ts.open[i], high: ts.high[i], low: ts.low[i], close: ts.close[i] })));
      const volume = tech.addHistogramSeries({ priceFormat: { type: "volume" }, priceScaleId: "", lastValueVisible: false, priceLineVisible: false });
      tech.priceScale("").applyOptions({ scaleMargins: { top: 0.82, bottom: 0 } });
      volume.setData(ts.time.map((t, i) => ({ time: t, value: ts.volume[i] || 0, color: alpha(ts.close[i] >= ts.open[i] ? c.up : c.down, 0.35) })));
      const line = (values, color) => {
        if (!values || !values.some((v) => v !== null)) return;
        const series = tech.addLineSeries({ color, lineWidth: 2, priceLineVisible: false, lastValueVisible: false, crosshairMarkerVisible: false });
        series.setData(ts.time.map((t, i) => (values[i] === null ? { time: t } : { time: t, value: values[i] })));
      };
      line(ts.sma20, c.accent);
      line(ts.sma50, c.warn);
      tech.timeScale().fitContent();
      charts.push(tech);

      if (rsiEl && ts.rsi14 && ts.rsi14.some((v) => v !== null)) {
        const rsiChart = LW.createChart(rsiEl, { ...baseOptions(c, true), timeScale: { visible: false, fixLeftEdge: true, fixRightEdge: true } });
        const rsi = rsiChart.addLineSeries({ color: c.accent, lineWidth: 2, priceLineVisible: false });
        rsi.setData(ts.time.map((t, i) => (ts.rsi14[i] === null ? { time: t } : { time: t, value: ts.rsi14[i] })));
        [[70, c.neg], [30, c.pos]].forEach(([price, color]) => rsi.createPriceLine({ price, color, lineWidth: 1, lineStyle: LW.LineStyle.Dashed, axisLabelVisible: true, title: "" }));
        rsiChart.priceScale("right").applyOptions({ autoScale: false, scaleMargins: { top: 0.08, bottom: 0.08 } });
        rsi.applyOptions({ autoscaleInfoProvider: () => ({ priceRange: { minValue: 0, maxValue: 100 } }) });
        let syncing = false;
        const sync = (from, to) => from.timeScale().subscribeVisibleLogicalRangeChange((range) => {
          if (!range || syncing) return;
          syncing = true; to.timeScale().setVisibleLogicalRange(range); syncing = false;
        });
        sync(tech, rsiChart); sync(rsiChart, tech);
        rsiChart.timeScale().fitContent();
        charts.push(rsiChart);
      }
    }
  }

  // ---------- Chapter rail, reading progress and "read" marks ----------
  const links = new Map([...document.querySelectorAll("[data-toc-link]")].map((a) => [a.dataset.tocLink, a]));
  const toc = document.querySelector(".story-toc");
  const readKey = `av_story_read:${root.dataset.story}`;
  let read = new Set();
  try { read = new Set(JSON.parse(localStorage.getItem(readKey) || "[]")); } catch (_) { /* storage unavailable */ }
  read.forEach((id) => links.get(id)?.classList.add("is-read"));
  function setActive(id) {
    links.forEach((a, key) => a.setAttribute("aria-current", String(key === id)));
    const a = links.get(id);
    if (a && toc && getComputedStyle(toc).display === "flex") {
      toc.scrollTo({ left: a.offsetLeft - toc.clientWidth / 2 + a.clientWidth / 2, behavior: reduceMotion ? "auto" : "smooth" });
    }
    if (a && !read.has(id)) {
      read.add(id); a.classList.add("is-read");
      try { localStorage.setItem(readKey, JSON.stringify([...read])); } catch (_) { /* ignore */ }
    }
  }
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => entries.forEach((e) => e.isIntersecting && setActive(e.target.id)),
      { rootMargin: "-30% 0px -60% 0px" });
    document.querySelectorAll("[data-chapter]").forEach((section) => io.observe(section));
  }
  const bar = document.getElementById("story-progress-bar");
  function progress() {
    if (!bar) return;
    const rect = root.getBoundingClientRect();
    const total = rect.height - innerHeight;
    bar.style.width = `${Math.min(100, Math.max(0, total > 0 ? -rect.top / total * 100 : 100))}%`;
  }
  addEventListener("scroll", progress, { passive: true });
  progress();



  const lot = document.querySelector(".story-lot");
  if (lot) {
    const move = lot.querySelector("#story-move"), lots = lot.querySelector("#story-lots");
    const lotQty = Number(lot.dataset.lotQuantity || 100);
    const quoteQty = Number(lot.dataset.quoteQuantity || 1);
    const ratio = quoteQty > 0 ? lotQty / quoteQty : 100;
    const currency = lot.dataset.currency || "INR";
    const symbol = currency === "INR" ? "₹" : `${currency} `;
    const quoteUnit = lot.dataset.quoteUnit || "per 10 g";
    const locale = currency === "INR" ? "en-IN" : "en-US";
    const update = () => {
      const m = Number(move.value), n = Number(lots.value), value = m * ratio * n;
      lot.querySelector("#story-move-out").textContent = `${symbol}${m.toLocaleString(locale)}`;
      lot.querySelector("#story-lots-out").textContent = String(n);
      lot.querySelector("#story-lot-sentence").textContent = `${symbol}${m.toLocaleString(locale)} ${quoteUnit} × ${ratio} × ${n} lot${n > 1 ? "s" : ""} = ${symbol}${value.toLocaleString(locale)} change in contract value.`;
    };
    move.addEventListener("input", update); lots.addEventListener("input", update); update();
  }

  // ---------- Initial draw and theme/resize updates ----------
  function drawAll() { drawFundamentals(); drawOutlook(); drawPriceCharts(); }
  drawAll();
  addEventListener("themechange", drawAll);
  let resizeTimer;
  if ("ResizeObserver" in window) {
    let lastWidth = 0;
    new ResizeObserver((entries) => {
      const width = Math.round(entries[0].contentRect.width);
      if (width === lastWidth) return;
      lastWidth = width;
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(() => { drawFundamentals(); drawOutlook(); }, 120);
    }).observe(root);
  }
})();
