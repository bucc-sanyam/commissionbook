(() => {
  const dialog = document.querySelector("[data-research-chat]");
  const opener = document.querySelector("[data-chat-open]");
  if (!dialog || !opener || typeof dialog.showModal !== "function") return;
  const form = dialog.querySelector("[data-chat-form]");
  const field = form.elements.question;
  const starters = dialog.querySelector("[data-chat-starters]");
  const status = dialog.querySelector("[data-chat-status]");
  const log = dialog.querySelector('[role="log"]');
  const body = dialog.querySelector(".story-chat__body");
  const askButton = form.querySelector('button[type="submit"]');
  const cancel = dialog.querySelector("[data-chat-cancel]");
  const retry = dialog.querySelector("[data-chat-retry]");
  let currentRequest = null;
  let lastQuestion = "";
  let topic = null;

  function appendTurn(reader) {
    const turn = document.createElement("article");
    turn.className = "story-chat__turn" + (reader ? " story-chat__turn--reader" : "");
    turn.setAttribute("aria-label", reader ? "Your question" : "Research answer");
    log.append(turn);
    return turn;
  }

  function textElement(tag, text) {
    const element = document.createElement(tag);
    element.textContent = text;
    return element;
  }

  function renderTable(data) {
    const container = document.createElement("div");
    container.className = "story-chat__table";
    container.tabIndex = 0;
    container.setAttribute("aria-label", data.caption);
    const table = document.createElement("table");
    table.append(textElement("caption", data.caption));
    const header = table.createTHead().insertRow();
    for (const label of data.headers) {
      const cell = textElement("th", label);
      cell.scope = "col";
      header.append(cell);
    }
    const rows = table.createTBody();
    for (const row of data.rows) {
      const line = rows.insertRow();
      row.forEach((value, index) => {
        const cell = textElement(index === 0 ? "th" : "td", value);
        if (index === 0) cell.scope = "row";
        line.append(cell);
      });
    }
    container.append(table);
    return container;
  }

  function showAnswer(result) {
    const turn = appendTurn(false);
    const links = new Map();
    for (const section of result.sections) {
      const block = document.createElement("div");
      block.className = "story-chat__section";
      if (section.table) {
        block.append(renderTable(section.table));
      } else {
        if (section.label) block.append(textElement("strong", section.label));
        if (section.text) block.append(textElement("p", section.text));
      }
      if (section.note) block.append(textElement("p", section.note));
      if (section.details) {
        const details = document.createElement("details");
        details.append(textElement("summary", section.table ? "Details and method" : "Read more"),
                       textElement("p", section.details));
        block.append(details);
      }
      for (const citation of section.citations) {
        let url;
        try { url = new URL(citation.href, location.href); } catch { continue; }
        const inside = url.origin === location.origin;
        if (inside && !url.pathname.startsWith("/analysis/")) continue;
        if (!inside && url.protocol !== "https:") continue;
        if (links.has(url.href)) continue;
        const link = textElement("a", citation.label);
        link.className = "story-chat__source";
        link.href = url.href;
        if (!inside) {
          link.target = "_blank";
          link.rel = "noopener noreferrer";
        } else {
          link.addEventListener("click", () => dialog.close());
        }
        links.set(url.href, link);
      }
      turn.append(block);
    }
    if (links.size) {
      const sources = document.createElement("div");
      sources.className = "story-chat__sources";
      sources.append(...links.values());
      turn.append(sources);
    }
    body.scrollTop += turn.getBoundingClientRect().top - body.getBoundingClientRect().top - 12;
  }

  function setBusy(busy) {
    cancel.hidden = !busy;
    askButton.disabled = busy;
    for (const button of starters.querySelectorAll("button")) button.disabled = busy;
  }

  function stopRequest() {
    const running = currentRequest;
    currentRequest = null;
    if (running) running.abort();
    setBusy(false);
    return Boolean(running);
  }

  async function ask(question, isRetry = false) {
    if (!question || currentRequest) return;
    const controller = new AbortController();
    currentRequest = controller;
    lastQuestion = question;
    retry.hidden = true;
    setBusy(true);
    if (!isRetry) appendTurn(true).textContent = question;
    field.value = "";
    status.textContent = "Looking through this story…";
    body.scrollTop = body.scrollHeight;
    try {
      const csrf = document.querySelector('meta[name="csrf-token"]')?.content || "";
      const response = await fetch(dialog.dataset.endpoint, {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf },
        body: JSON.stringify({ question, context: dialog.dataset.context, topic }),
        signal: controller.signal,
      });
      const result = await response.json().catch(() => ({}));
      if (currentRequest !== controller) return;
      if (!response.ok) {
        status.textContent = result.error || "Research chat is temporarily unavailable.";
        retry.hidden = ![429, 500, 502, 503, 504].includes(response.status);
        if ([401, 403, 404, 409].includes(response.status)) topic = null;
        return;
      }
      showAnswer(result);
      topic = result.topic || null;
      status.textContent = "";
    } catch (_) {
      if (currentRequest === controller) {
        status.textContent = "Could not reach research chat.";
        retry.hidden = false;
      }
    } finally {
      if (currentRequest === controller) {
        currentRequest = null;
        setBusy(false);
        field.focus({ preventScroll: true });
      }
    }
  }

  opener.addEventListener("click", () => { dialog.showModal(); field.focus(); });
  dialog.querySelector("[data-chat-close]").addEventListener("click", () => dialog.close());
  dialog.addEventListener("close", () => {
    if (stopRequest()) status.textContent = "Request cancelled.";
    opener.focus({ preventScroll: true });
  });
  form.addEventListener("submit", event => { event.preventDefault(); ask(field.value.trim()); });
  for (const button of starters.querySelectorAll("[data-chat-starter]")) {
    button.addEventListener("click", () => ask(button.textContent.trim()));
  }
  cancel.addEventListener("click", () => {
    stopRequest();
    status.textContent = "Request cancelled.";
    retry.hidden = !lastQuestion;
    field.focus();
  });
  retry.addEventListener("click", () => ask(lastQuestion, true));
  dialog.querySelector("[data-chat-clear]").addEventListener("click", () => {
    stopRequest();
    topic = null;
    lastQuestion = "";
    retry.hidden = true;
    log.replaceChildren();
    field.value = "";
    status.textContent = "Conversation cleared.";
    field.focus();
  });
})();
