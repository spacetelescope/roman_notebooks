document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".bd-sidebar-primary li.has-children > details > summary").forEach((summary) => {
    const link = summary.parentElement.previousElementSibling;
    if (
      link?.matches("a.reference") &&
      link.textContent.trim() &&
      !summary.textContent.trim() &&
      !summary.hasAttribute("aria-label") &&
      !summary.hasAttribute("aria-labelledby") &&
      !summary.hasAttribute("title")
    ) {
      summary.setAttribute("aria-label", `Toggle navigation for ${link.textContent.trim()}`);
    }
  });
});
