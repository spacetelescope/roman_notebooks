(() => {
  function labelToctreeSummaries() {
    document.querySelectorAll("li.has-children > details > summary").forEach((summary) => {
      if (summary.textContent.trim() || summary.hasAttribute("aria-label") || summary.hasAttribute("aria-labelledby") || summary.hasAttribute("title")) {
        return;
      }

      const link = summary.closest("li").querySelector(":scope > a");
      const label = link?.textContent.trim();
      summary.setAttribute("aria-label", label ? `Toggle navigation for ${label}` : "Toggle navigation");
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", labelToctreeSummaries);
  } else {
    labelToctreeSummaries();
  }
})();
