document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".bd-sidenav .has-children > details > summary").forEach((summary) => {
    const section = summary.parentElement.previousElementSibling?.textContent.trim();
    if (
      section &&
      !summary.textContent.trim() &&
      !summary.hasAttribute("aria-label") &&
      !summary.hasAttribute("aria-labelledby") &&
      !summary.hasAttribute("title")
    ) {
      summary.setAttribute("aria-label", `Toggle subsections of ${section}`);
    }
  });
});
