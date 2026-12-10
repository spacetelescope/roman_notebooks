document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".bd-docs-nav li.has-children > details > summary").forEach((summary) => {
    if (summary.textContent.trim() || summary.hasAttribute("aria-label") ||
        summary.hasAttribute("aria-labelledby") || summary.hasAttribute("title")) {
      return;
    }

    const link = summary.parentElement.parentElement.querySelector(":scope > a");
    const section = link && link.textContent.trim();
    if (section) {
      summary.setAttribute("aria-label", `Toggle navigation for ${section}`);
    }
  });
});
