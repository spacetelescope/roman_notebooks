document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".bd-sidebar-primary li.has-children > details > summary").forEach((summary) => {
    if (summary.textContent.trim() || summary.hasAttribute("aria-label") ||
        summary.hasAttribute("aria-labelledby") || summary.hasAttribute("title")) {
      return;
    }

    const link = summary.parentElement.previousElementSibling;
    const label = link?.matches("a.reference") ? link.textContent.trim() : "";
    if (label) {
      summary.setAttribute("aria-label", `Toggle ${label} navigation`);
    }
  });
});
