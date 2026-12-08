(function () {
  const bundle = window.__ANALYSIS_BUNDLE__;
  if (!bundle) return;

  const chartContainer = document.getElementById("forecast-chart-container");
  const unavailableBanner = document.getElementById("forecast-unavailable-banner");
  const scenarioCards = document.getElementById("scenario-cards");
  const tableBody = document.querySelector("#forecast-data-table tbody");
  let currentHorizon = "1m";
  let chart = null;
  let resizeObserver = null;

  function themeColors() {
    const styles = getComputedStyle(document.documentElement);
    return {
      bg: styles.getPropertyValue("--card").trim() || "#ffffff",
      text: styles.getPropertyValue("--text").trim() || "#202529",
      border: styles.getPropertyValue("--border").trim() || "#dcd8cf",
      accent: styles.getPropertyValue("--accent").trim() || "#542d49",
      positive: styles.getPropertyValue("--positive").trim() || "#236146",
      negative: styles.getPropertyValue("--negative").trim() || "#913e42",
    };
  }

  function renderChartAndTable(horizon) {
    currentHorizon = horizon;
    const forecasts = bundle.forecasts || [];
    const fc = forecasts.find((f) => f.horizon === horizon);
    const quotes = bundle.quotes || [];
    const colors = themeColors();

    if (tableBody) {
      tableBody.innerHTML = "";
      quotes.slice(-5).forEach((q) => {
        const tr = document.createElement("tr");
        tr.innerHTML = `<td>Observed</td><td>${q.timestamp.slice(0, 10)}</td><td>${q.close}</td><td>${q.delay_status}</td>`;
        tableBody.appendChild(tr);
      });
      if (fc && !fc.unavailable_reason) {
        [
          ["Downside", fc.downside],
          ["Central", fc.central],
          ["Upside", fc.upside],
        ].forEach(([label, val]) => {
          const tr = document.createElement("tr");
          tr.innerHTML = `<td>${label} (${fc.range_label})</td><td>${fc.target_date}</td><td>${val}</td><td>${fc.evaluation_status}</td>`;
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
        const pct = (v) => (((v - fc.anchor_price) / fc.anchor_price) * 100).toFixed(1);
        scenarioCards.innerHTML = `
          <div class="scenario-card"><span class="muted">Downside</span><strong>${fc.downside}</strong><span class="muted">${pct(fc.downside)}%</span></div>
          <div class="scenario-card"><span class="muted">Central</span><strong>${fc.central}</strong><span class="muted">${pct(fc.central)}%</span></div>
          <div class="scenario-card"><span class="muted">Upside</span><strong>${fc.upside}</strong><span class="muted">+${pct(fc.upside)}%</span></div>
        `;
      }
    }

    if (!chartContainer || typeof window.LightweightCharts === "undefined") return;
    if (chart) {
      chart.remove();
      chart = null;
    }
    chart = window.LightweightCharts.createChart(chartContainer, {
      layout: { background: { color: colors.bg }, textColor: colors.text },
      grid: { vertLines: { color: colors.border }, horzLines: { color: colors.border } },
      width: chartContainer.clientWidth || 500,
      height: 300,
    });

    const obsSeries = chart.addLineSeries({ color: colors.accent, lineWidth: 2, title: `Observed (${bundle.asset.units})` });
    const obsData = quotes.map((q) => ({ time: q.timestamp.slice(0, 10), value: q.close }));
    obsSeries.setData(obsData);

    if (fc && !fc.unavailable_reason && obsData.length > 0) {
      const lastPoint = obsData[obsData.length - 1];
      const addGuide = (val, color, title) => {
        const s = chart.addLineSeries({ color, lineWidth: 2, lineStyle: 2, title });
        s.setData([lastPoint, { time: fc.target_date, value: val }]);
      };
      addGuide(fc.downside, colors.negative, "Downside");
      addGuide(fc.central, colors.accent, "Central");
      addGuide(fc.upside, colors.positive, "Upside");
    }
    chart.timeScale().fitContent();
  }

  document.querySelectorAll(".horizon-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".horizon-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      renderChartAndTable(btn.dataset.horizon);
    });
  });

  if (chartContainer && typeof ResizeObserver !== "undefined") {
    resizeObserver = new ResizeObserver(() => {
      if (chart && chartContainer.clientWidth) {
        chart.applyOptions({ width: chartContainer.clientWidth });
      }
    });
    resizeObserver.observe(chartContainer);
  }

  window.addEventListener("themechange", () => renderChartAndTable(currentHorizon));
  renderChartAndTable(currentHorizon);

  // Glossary dialog
  const dialog = document.getElementById("glossary-dialog");
  const dialogTitle = document.getElementById("glossary-dialog-title");
  const dialogBody = document.getElementById("glossary-dialog-body");
  const closeBtn = document.getElementById("glossary-close-btn");
  let lastFocused = null;

  async function openTerm(termId) {
    lastFocused = document.activeElement;
    const res = await fetch(`/analysis/api/glossary/${encodeURIComponent(termId)}`);
    if (!res.ok) return;
    const data = await res.json();
    const entry = data.entry;
    dialogTitle.textContent = entry.term;
    dialogBody.innerHTML = `
      <p>${entry.short_definition}</p>
      <p><strong>Why it matters:</strong> ${entry.why_it_matters}</p>
      ${entry.formula ? `<p><strong>Formula:</strong> <code>${entry.formula}</code></p>` : ""}
      <p><strong>Limitation:</strong> ${entry.limitation}</p>
      <div class="card" style="margin-top:0.5rem;">
        <strong>Concept check:</strong>
        <p>${entry.check_question}</p>
        <div id="check-options">${entry.check_options.map((opt, idx) => `<button type="button" class="btn btn-secondary btn-sm check-opt" data-idx="${idx}">${opt}</button>`).join(" ")}</div>
        <p id="check-feedback" class="muted"></p>
      </div>
      <div style="margin-top:0.5rem;display:flex;gap:0.5rem;">
        <button type="button" id="save-term-btn" class="btn btn-primary btn-sm">Save to Vocabulary</button>
        <a href="${entry.source_url}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-sm">Source</a>
      </div>
    `;
    dialogBody.querySelectorAll(".check-opt").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const r = await fetch("/analysis/api/learning/check", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ term_id: termId, selected_index: Number(btn.dataset.idx) }),
        });
        const out = await r.json();
        const fb = document.getElementById("check-feedback");
        fb.textContent = (out.result.correct ? "Correct! " : "Not quite. ") + out.result.explanation;
      });
    });
    const saveBtn = document.getElementById("save-term-btn");
    if (saveBtn) {
      saveBtn.addEventListener("click", async () => {
        await fetch("/analysis/api/learning/progress", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ term_id: termId, saved: true }),
        });
        saveBtn.textContent = "Saved";
      });
    }
    if (dialog && typeof dialog.showModal === "function") dialog.showModal();
  }

  document.querySelectorAll(".term-chip").forEach((btn) => {
    btn.addEventListener("click", () => openTerm(btn.dataset.termId));
  });
  if (closeBtn && dialog) {
    closeBtn.addEventListener("click", () => {
      dialog.close();
      if (lastFocused && typeof lastFocused.focus === "function") lastFocused.focus();
    });
    dialog.addEventListener("close", () => {
      if (lastFocused && typeof lastFocused.focus === "function") lastFocused.focus();
    });
  }
})();
