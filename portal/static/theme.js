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
