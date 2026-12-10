document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".bd-sidebar-primary li.has-children > details > summary").forEach((summary) => {
    if (summary.hasAttribute("aria-label") || summary.hasAttribute("aria-labelledby") ||
        summary.hasAttribute("title") || summary.textContent.trim()) {
      return;
    }

    const link = summary.closest("li").querySelector(":scope > a");
    const title = link?.textContent.trim();
    if (title) {
      summary.setAttribute("aria-label", `Toggle navigation for ${title}`);
    }
  });
});
