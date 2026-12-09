(function () {
  const bundle = window.__ANALYSIS_BUNDLE__;
  if (!bundle) return;

  const chartContainer = document.getElementById("forecast-chart-container");
  const unavailableBanner = document.getElementById("forecast-unavailable-banner");
  const scenarioCards = document.getElementById("scenario-cards");
  const tableBody = document.querySelector("#forecast-data-table tbody");
  const csrfToken = document.querySelector('meta[name="csrf-token"]')?.content;
  let currentHorizon = "1m";

  const priceFormat = new Intl.NumberFormat("en-IN", {
    style: "currency", currency: "INR", maximumFractionDigits: 2,
  });

  function themeColors() {
    const styles = getComputedStyle(document.documentElement);
    return {
      text: styles.getPropertyValue("--ink").trim() || "#202529",
      muted: styles.getPropertyValue("--muted").trim() || "#565f62",
      border: styles.getPropertyValue("--line").trim() || "#dcd8cf",
      accent: styles.getPropertyValue("--accent").trim() || "#542d49",
      positive: styles.getPropertyValue("--positive").trim() || "#236146",
      negative: styles.getPropertyValue("--negative").trim() || "#913e42",
    };
  }

  function renderChartAndTable(horizon) {
    currentHorizon = horizon;
    const forecasts = bundle.forecasts || [];
    const fc = forecasts.find((f) => f.horizon === horizon);
    const history = new Map();
    for (const quote of bundle.quotes || []) {
      if (quote.series_id !== bundle.series[0]?.series_id) continue;
      const day = quote.timestamp.slice(0, 10);
      if (/^\d{4}-\d{2}-\d{2}$/.test(day) && Number(quote.close) > 0) {
        const previous = history.get(day);
        if (!previous || Date.parse(quote.timestamp) >= Date.parse(previous.timestamp)) {
          history.set(day, quote);
        }
      }
    }
    const quotes = [...history.values()].sort((a, b) => a.timestamp.localeCompare(b.timestamp));
    const colors = themeColors();

    if (tableBody) {
      tableBody.innerHTML = "";
      quotes.forEach((q) => {
        const tr = document.createElement("tr");
        [q.delay_status === "fixture" ? "Sample" : "Observed", q.timestamp.slice(0, 10), q.close, q.delay_status].forEach((value) => {
          const td = document.createElement("td");
          td.textContent = value;
          tr.appendChild(td);
        });
        tableBody.appendChild(tr);
      });
      if (fc && !fc.unavailable_reason) {
        [
          ["Downside", fc.downside],
          ["Central", fc.central],
          ["Upside", fc.upside],
        ].forEach(([label, val]) => {
          const tr = document.createElement("tr");
          [`${label} (${fc.range_label})`, fc.target_date, val, fc.evaluation_status].forEach((value) => {
            const td = document.createElement("td");
            td.textContent = value;
            tr.appendChild(td);
          });
          tableBody.appendChild(tr);
        });
      }
    }

    if (scenarioCards) {
      if (!fc || fc.unavailable_reason) {
        scenarioCards.innerHTML = "";
        if (unavailableBanner) {
          unavailableBanner.hidden = false;
          unavailableBanner.textContent = (fc && fc.unavailable_reason) || "Forecast unavailable for this horizon.";
        }
      } else {
        if (unavailableBanner) unavailableBanner.hidden = true;
        const pct = (v) => {
          if (!(fc.anchor_price > 0)) return "—";
          const change = ((v - fc.anchor_price) / fc.anchor_price) * 100;
          return `${change > 0 ? "+" : ""}${change.toFixed(1)}%`;
        };
        scenarioCards.innerHTML = `
          <div class="scenario-card scenario-down"><span class="scenario-label">Lower example</span><strong>${priceFormat.format(fc.downside)}</strong><span class="muted">${pct(fc.downside)} from start</span></div>
          <div class="scenario-card scenario-central"><span class="scenario-label">Middle example</span><strong>${priceFormat.format(fc.central)}</strong><span class="muted">${pct(fc.central)} from start</span></div>
          <div class="scenario-card scenario-up"><span class="scenario-label">Higher example</span><strong>${priceFormat.format(fc.upside)}</strong><span class="muted">${pct(fc.upside)} from start</span></div>
        `;
      }
    }

    if (!chartContainer) return;
    chartContainer.replaceChildren();
    const issueTime = fc?.issue_time || fc?.issued_at;
    const usableForecast = fc && !fc.unavailable_reason && issueTime &&
      Number(fc.anchor_price) > 0 && ["downside", "central", "upside"].every((key) => Number(fc[key]) > 0) &&
      fc.target_date > issueTime.slice(0, 10);
    chartContainer.setAttribute("aria-label", usableForecast
      ? `${chartContainer.dataset.historyLabel} price history and three example end values. Exact values are available in the table below.`
      : `${chartContainer.dataset.historyLabel} price history. No example end values are available for this period.`);
    const plotQuotes = usableForecast
      ? quotes.filter((quote) => Date.parse(quote.timestamp) <= Date.parse(issueTime))
      : quotes;
    if (!plotQuotes.length) {
      chartContainer.textContent = "No price history is available for this view.";
      return;
    }

    const ns = "http://www.w3.org/2000/svg";
    const svgNode = (tag, attributes, text) => {
      const node = document.createElementNS(ns, tag);
      Object.entries(attributes).forEach(([name, value]) => node.setAttribute(name, String(value)));
      if (text !== undefined) node.textContent = text;
      return node;
    };
    const width = Math.max(chartContainer.clientWidth, 300);
    const svg = svgNode("svg", { viewBox: `0 0 ${width} 280`, "aria-hidden": "true" });
    const left = 4, right = width - 94, split = usableForecast ? left + (right - left) * .68 : right, top = 18, bottom = 220;
    const defs = svgNode("defs", {});
    const gradient = svgNode("linearGradient", { id: "forecast-history-fill", x1: "0", x2: "0", y1: "0", y2: "1" });
    gradient.append(svgNode("stop", { offset: "0%", "stop-color": colors.accent, "stop-opacity": ".14" }));
    gradient.append(svgNode("stop", { offset: "100%", "stop-color": colors.accent, "stop-opacity": "0" }));
    defs.append(gradient);
    svg.append(defs);
    const points = plotQuotes.map((quote) => Number(quote.close));
    if (usableForecast) points.push(Number(fc.anchor_price), Number(fc.downside), Number(fc.central), Number(fc.upside));
    const min = Math.min(...points), max = Math.max(...points);
    const padding = Math.max((max - min) * .17, max * .005, 0.01);
    const low = min - padding, high = max + padding;
    const y = (value) => bottom - (value - low) / (high - low) * (bottom - top);
    const anchorX = usableForecast ? split : right;
    for (let i = 0; i < 4; i++) {
      const value = low + (high - low) * i / 3;
      svg.append(svgNode("line", { x1: left, y1: y(value), x2: right, y2: y(value), stroke: colors.border, "stroke-width": 1, opacity: ".65" }));
      svg.append(svgNode("text", { x: width - 2, y: y(value) + 4, fill: colors.muted, "text-anchor": "end", "font-size": 11 }, priceFormat.format(value)));
    }
    if (usableForecast) {
      svg.append(svgNode("line", { x1: split, y1: top, x2: split, y2: bottom, stroke: colors.border, "stroke-dasharray": "2 6" }));
    }
    const quoteRight = usableForecast ? split - 10 : anchorX;
    const historyPath = plotQuotes.map((quote, index) => {
      const x = left + index / Math.max(1, plotQuotes.length - 1) * (quoteRight - left);
      return `${index ? "L" : "M"} ${x.toFixed(2)} ${y(Number(quote.close)).toFixed(2)}`;
    }).join(" ");
    if (plotQuotes.length > 1) {
      svg.append(svgNode("path", { d: `${historyPath} L ${quoteRight} ${bottom} L ${left} ${bottom} Z`, fill: "url(#forecast-history-fill)", class: "forecast-area" }));
    }
    svg.append(svgNode("path", { d: historyPath, fill: "none", stroke: colors.accent, "stroke-width": 2.5, "stroke-linecap": "round", "stroke-linejoin": "round", class: "forecast-history" }));
    if (usableForecast) {
      const anchorY = y(Number(fc.anchor_price));
      const lastQuoteX = plotQuotes.length === 1 ? left : quoteRight;
      svg.append(svgNode("line", {
        x1: lastQuoteX, y1: y(Number(plotQuotes[plotQuotes.length - 1].close)),
        x2: split, y2: anchorY, stroke: colors.accent, "stroke-width": 1.5,
        "stroke-dasharray": "2 4", class: "forecast-connector",
      }));
      [["downside", colors.negative], ["central", colors.accent], ["upside", colors.positive]].forEach(([key, color]) => {
        const targetY = y(Number(fc[key]));
        svg.append(svgNode("line", {
          x1: split, y1: anchorY, x2: right, y2: targetY,
          stroke: color, "stroke-width": key === "central" ? 1.8 : 1.5,
          "stroke-dasharray": "4 6", "stroke-linecap": "round", class: "forecast-guide",
        }));
        const marker = svgNode("g", { class: "forecast-point" });
        marker.append(svgNode("circle", { cx: right, cy: targetY, r: 4, fill: color }));
        svg.append(marker);
      });
      svg.append(svgNode("circle", { cx: split, cy: anchorY, r: 3, fill: colors.accent, class: "forecast-point" }));
    }
    const dateLabel = (value) => {
      const parsed = new Date(`${value.slice(0, 10)}T12:00:00Z`);
      return Number.isNaN(parsed.getTime()) ? value.slice(0, 10) : new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" }).format(parsed);
    };
    svg.append(svgNode("text", { x: left, y: 251, fill: colors.muted, "font-size": 11 }, dateLabel(plotQuotes[0].timestamp)));
    if (usableForecast) {
      svg.append(svgNode("text", { x: split, y: 270, fill: colors.muted, "text-anchor": "middle", "font-size": 11 }, `Issued ${dateLabel(issueTime)}`));
      svg.append(svgNode("text", { x: right, y: 251, fill: colors.muted, "text-anchor": "end", "font-size": 11 }, dateLabel(fc.target_date)));
    } else {
      svg.append(svgNode("text", { x: right, y: 251, fill: colors.muted, "text-anchor": "end", "font-size": 11 }, dateLabel(plotQuotes[plotQuotes.length - 1].timestamp)));
    }
    chartContainer.append(svg);
  }

  document.querySelectorAll(".horizon-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".horizon-btn").forEach((b) => {
        b.classList.toggle("active", b === btn);
        b.setAttribute("aria-pressed", String(b === btn));
      });
      renderChartAndTable(btn.dataset.horizon);
    });
  });

  window.addEventListener("themechange", () => renderChartAndTable(currentHorizon));
  if (chartContainer && typeof ResizeObserver !== "undefined") {
    let lastWidth = 0;
    new ResizeObserver((entries) => {
      const width = Math.round(entries[0].contentRect.width);
      if (width && width !== lastWidth) {
        lastWidth = width;
        renderChartAndTable(currentHorizon);
      }
    }).observe(chartContainer);
  }
  renderChartAndTable(currentHorizon);
})();
