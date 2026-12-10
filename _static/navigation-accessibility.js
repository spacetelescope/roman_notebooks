document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".bd-sidebar-primary li.has-children > details > summary").forEach((summary) => {
    if (summary.textContent.trim() || summary.getAttribute("aria-label")?.trim() ||
        summary.getAttribute("aria-labelledby") || summary.getAttribute("title")?.trim()) {
      return;
    }

    const link = summary.parentElement.parentElement.querySelector(":scope > a");
    const section = link?.textContent.trim();
    summary.setAttribute("aria-label", section ? `Toggle navigation for ${section}` : "Toggle navigation section");
  });
});
