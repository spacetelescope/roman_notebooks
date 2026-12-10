document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".bd-docs-nav li.has-children > details > summary").forEach((summary) => {
    const link = summary.parentElement.previousElementSibling;
    if (!summary.textContent.trim() && !summary.hasAttribute("aria-label") &&
        !summary.hasAttribute("aria-labelledby") && link?.matches("a.reference")) {
      summary.setAttribute("aria-label", `Toggle ${link.textContent.trim()} navigation`);
    }
  });
});
