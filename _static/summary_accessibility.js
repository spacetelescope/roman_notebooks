(() => {
  const labelToctreeSummaries = () => {
    document.querySelectorAll("details > summary").forEach((summary) => {
      if (summary.textContent.trim() || summary.hasAttribute("aria-label") || summary.title) {
        return;
      }

      const link = summary.parentElement.parentElement.querySelector(":scope > a");
      const label = link?.textContent.trim();
      if (label) {
        summary.setAttribute("aria-label", `Toggle ${label} submenu`);
      }
    });
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", labelToctreeSummaries, { once: true });
  } else {
    labelToctreeSummaries();
  }
})();
