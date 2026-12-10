document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".bd-docs-nav li.has-children > details > summary").forEach((summary) => {
    const link = summary.parentElement.parentElement.querySelector(":scope > a");
    if (link && !summary.textContent.trim() && !summary.hasAttribute("aria-label") && !summary.hasAttribute("aria-labelledby")) {
      summary.setAttribute("aria-label", `Toggle ${link.textContent.trim()} navigation`);
    }
  });
});
