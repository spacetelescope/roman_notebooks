document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".bd-docs-nav li.has-children > details > summary").forEach((summary) => {
    const link = summary.parentElement.previousElementSibling;
    if (!summary.textContent.trim() && !summary.hasAttribute("aria-label") &&
        !summary.hasAttribute("aria-labelledby") && link?.matches("a.reference")) {
      const title = link.textContent.trim();
      if (title) {
        summary.setAttribute("aria-label", `Toggle navigation for ${title}`);
      }
    }
  });
});
