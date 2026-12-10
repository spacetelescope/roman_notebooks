document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("nav.bd-docs-nav li.has-children > details > summary").forEach((summary) => {
    if (summary.textContent.trim() || summary.getAttribute("aria-label") ||
        summary.getAttribute("aria-labelledby") || summary.getAttribute("title")) {
      return;
    }

    const link = summary.closest("li").querySelector(":scope > a.reference");
    const title = link?.textContent.trim();
    if (title) {
      summary.setAttribute("aria-label", `Toggle navigation for ${title}`);
    }
  });
});
