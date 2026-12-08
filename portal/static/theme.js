(function () {
  const STORAGE_KEY = "av_theme_preference";
  const mq = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;

  function readPref() {
    try {
      const val = window.localStorage.getItem(STORAGE_KEY);
      if (val === "light" || val === "dark" || val === "system") return val;
    } catch (_) {}
    return "light";
  }

  function writePref(pref) {
    try {
      window.localStorage.setItem(STORAGE_KEY, pref);
    } catch (_) {}
  }

  function resolveTheme(pref) {
    if (pref === "system") {
      return mq && mq.matches ? "dark" : "light";
    }
    return pref === "dark" ? "dark" : "light";
  }

  function applyTheme(pref) {
    const resolved = resolveTheme(pref);
    document.documentElement.setAttribute("data-theme", resolved);
    document.documentElement.setAttribute("data-theme-pref", pref);
    window.dispatchEvent(new CustomEvent("themechange", { detail: { theme: resolved, preference: pref } }));
  }

  window.__AV_THEME__ = {
    getPreference: readPref,
    setPreference: function (pref) {
      writePref(pref);
      applyTheme(pref);
    },
  };

  if (mq && typeof mq.addEventListener === "function") {
    mq.addEventListener("change", function () {
      if (readPref() === "system") applyTheme("system");
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    const select = document.getElementById("theme-preference-select");
    if (select) {
      select.value = readPref();
      select.addEventListener("change", function () {
        window.__AV_THEME__.setPreference(select.value);
      });
    }
  });
})();
