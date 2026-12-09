(function () {
  "use strict";
  const dialog = document.getElementById("glossary-dialog");
  if (!dialog) return;
  const title = document.getElementById("glossary-dialog-title");
  const body = document.getElementById("glossary-dialog-body");
  const csrf = document.querySelector('meta[name="csrf-token"]')?.content;
  const CALC_INPUTS = {
    pe: [["price", "Share price (₹)"], ["eps", "Annual EPS (₹)"]],
    pb: [["price", "Share price (₹)"], ["book_value_per_share", "Book value per share (₹)"]],
    eps: [["net_profit", "Net profit (₹)"], ["shares", "Number of shares"]],
    face_value_dividend: [["face_value", "Face value (₹)"], ["dividend_pct", "Dividend (%)"]],
    mcx_gold_lot: [["move_per_10g", "Move per 10 g (₹)"], ["lots", "Lots"]],
    operating_margin: [["operating_profit", "Operating profit (₹ cr)"], ["sales", "Sales (₹ cr)"]],
    cagr: [["start", "Starting value"], ["end", "Ending value"], ["years", "Years"]],
  };
  const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]);
  let lastFocus = null;
  async function post(url, payload) {
    const res = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf }, body: JSON.stringify(payload) });
    if (!res.ok) throw new Error(`Request failed (${res.status})`);
    return res.json();
  }
  async function openTerm(termId) {
    lastFocus = document.activeElement;
    title.textContent = "Market concept";
    body.textContent = "Loading…";
    if (!dialog.open) dialog.showModal();
    let entry;
    try {
      const res = await fetch(`/analysis/api/glossary/${encodeURIComponent(termId)}`);
      if (!res.ok) throw new Error(`Request failed (${res.status})`);
      entry = (await res.json()).entry;
    } catch (error) { body.textContent = `This lesson could not load. ${error.message}`; return; }
    title.textContent = entry.term;
    const inputs = CALC_INPUTS[entry.calculator_kind] || [];
    body.innerHTML = `
      <p>${esc(entry.short_definition)}</p>
      <p><strong>Why it matters.</strong> ${esc(entry.why_it_matters)}</p>
      ${entry.formula ? `<p class="glossary-formula">${esc(entry.formula)}</p>` : ""}
      ${entry.calculator_kind === "eps" ? `<form class="glossary-calc glossary-eps">
        <p class="glossary-eps-hint">Try an example: move either slider to see what each share earns. These are illustrative numbers, not company data.</p>
        <label>Net profit <span data-eps-profit></span>
          <input type="range" name="net_profit" min="-1000000000" max="1000000000" step="1000000" value="100000000">
          <span class="glossary-range-limits"><span>−₹100 cr (loss)</span><span>₹100 cr</span></span>
        </label>
        <label>Weighted average shares <span data-eps-shares></span>
          <input type="range" name="shares" min="1000000" max="100000000" step="1000000" value="10000000">
          <span class="glossary-range-limits"><span>10 lakh</span><span>10 cr</span></span>
        </label>
        <output aria-live="polite" aria-atomic="true"></output>
        <p class="glossary-eps-hint">Keep shares fixed and raise profit: EPS rises. Keep positive profit fixed and add shares: EPS falls (dilution).</p>
      </form>` : inputs.length ? `<form class="glossary-calc">${inputs.map(([k, label]) => `<label>${esc(label)}<input type="number" step="any" inputmode="decimal" name="${k}" value="${esc(entry.example_inputs?.[k] ?? "")}"></label>`).join("")}<output aria-live="polite"></output></form>` : ""}
      <p><strong>Watch out.</strong> ${esc(entry.limitation)}</p>
      <fieldset class="glossary-check"><legend>${esc(entry.check_question)}</legend>
        ${entry.check_options.map((o, i) => `<button type="button" class="btn btn-sm" data-idx="${i}">${esc(o)}</button>`).join("")}
        <p class="glossary-feedback" role="status"></p></fieldset>
      <div class="glossary-actions"><button type="button" class="btn btn-primary btn-sm" data-save>Save to my vocabulary</button>
        <a class="btn btn-sm" href="${esc(entry.source_url)}" target="_blank" rel="noopener noreferrer">Read more</a></div>
      <p class="glossary-feedback" data-save-status role="status"></p>`;
    const form = body.querySelector(".glossary-calc");
    if (form) {
      let timer;
      const run = () => {
        if (entry.calculator_kind === "eps") {
          const profit = form.elements.namedItem("net_profit");
          const shares = form.elements.namedItem("shares");
          const format = (value) => Number(value).toLocaleString("en-IN", { maximumFractionDigits: 2 });
          const profitLabel = `₹${format(Number(profit.value) / 10000000)} cr`;
          const sharesLabel = `${format(Number(shares.value) / 10000000)} cr shares`;
          form.querySelector("[data-eps-profit]").textContent = profitLabel;
          form.querySelector("[data-eps-shares]").textContent = sharesLabel;
          profit.setAttribute("aria-valuetext", profitLabel);
          shares.setAttribute("aria-valuetext", sharesLabel);
          form.querySelector("output").textContent = `${profitLabel} ÷ ${sharesLabel} = ₹${format(Number(profit.value) / Number(shares.value))} EPS${Number(profit.value) < 0 ? " (loss per share)" : " per share"}`;
          return;
        }
        clearTimeout(timer);
        timer = setTimeout(async () => {
          const values = Object.fromEntries([...new FormData(form)].map(([k, v]) => [k, Number(v)]));
          try {
            const out = await post("/analysis/api/learning/calculate", { kind: entry.calculator_kind, inputs: values });
            form.querySelector("output").textContent = out.ok ? out.note : out.error;
          } catch (error) { form.querySelector("output").textContent = error.message; }
        }, 250);
      };
      form.addEventListener("input", run);
      form.addEventListener("submit", (e) => e.preventDefault());
      run();
    }
    body.querySelectorAll("[data-idx]").forEach((btn) => btn.addEventListener("click", async () => {
      const feedback = body.querySelector(".glossary-check .glossary-feedback");
      try {
        const out = await post("/analysis/api/learning/check", { term_id: termId, selected_index: Number(btn.dataset.idx) });
        feedback.textContent = (out.result.correct ? "Correct. " : "Not quite. ") + out.result.explanation;
        btn.setAttribute("aria-pressed", "true");
      } catch (error) { feedback.textContent = `Your answer could not be checked. ${error.message}`; }
    }));
    body.querySelector("[data-save]").addEventListener("click", async (event) => {
      const saveBtn = event.currentTarget; // currentTarget is null after await
      const status = body.querySelector("[data-save-status]");
      try {
        await post("/analysis/api/learning/progress", { term_id: termId, saved: true });
        saveBtn.textContent = "Saved";
        status.textContent = "Saved to your vocabulary.";
      } catch (error) { status.textContent = `This term could not be saved. ${error.message}`; }
    });
  }
  document.addEventListener("click", (event) => {
    const chip = event.target.closest(".term-chip[data-term-id]");
    if (chip) openTerm(chip.dataset.termId);
  });
  document.getElementById("glossary-close-btn")?.addEventListener("click", () => dialog.close());
  dialog?.addEventListener("close", () => lastFocus?.focus?.());

})();
