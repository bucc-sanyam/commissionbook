(function () {
  const root = document.documentElement;
  const key = "av_theme_preference";
  let preference = "light";
  try {
    preference = localStorage.getItem(key) || preference;
  } catch (_) {
    // Switching still works for this page when storage is unavailable.
  }
  let dark = preference === "dark" ||
    (preference === "system" && window.matchMedia("(prefers-color-scheme: dark)").matches);
  root.dataset.theme = dark ? "dark" : "light";

  document.addEventListener("DOMContentLoaded", () => {
    const buttons = document.querySelectorAll("[data-theme-toggle]");
    function updateButtons() {
      buttons.forEach(button => {
        button.setAttribute("aria-pressed", String(dark));
        button.title = dark ? "Switch to light theme" : "Switch to dark theme";
      });
    }
    updateButtons();
    buttons.forEach(button => button.addEventListener("click", () => {
      dark = !dark;
      root.dataset.theme = dark ? "dark" : "light";
      try {
        localStorage.setItem(key, root.dataset.theme);
      } catch (_) {
        // The current page has already switched.
      }
      updateButtons();
      window.dispatchEvent(new CustomEvent("themechange", {detail: {theme: root.dataset.theme}}));
    }));
  });
})();
