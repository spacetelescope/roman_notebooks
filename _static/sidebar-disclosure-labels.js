document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".bd-docs-nav li.has-children > details > summary").forEach((summary) => {
    const link = summary.parentElement.previousElementSibling;
    if (
      !summary.textContent.trim() &&
      !summary.hasAttribute("aria-label") &&
      !summary.hasAttribute("aria-labelledby") &&
      !summary.hasAttribute("title") &&
      link && link.matches("a.reference") && link.textContent.trim()
    ) {
      summary.setAttribute("aria-label", `Toggle ${link.textContent.trim()} navigation`);
    }
  });
});
