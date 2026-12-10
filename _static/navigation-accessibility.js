document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("nav.bd-docs-nav li.has-children > details > summary").forEach((summary) => {
    if (summary.textContent.trim() || summary.getAttribute("aria-label") ||
        summary.getAttribute("aria-labelledby") || summary.getAttribute("title")) {
      return;
    }

    const heading = summary.parentElement.previousElementSibling?.textContent.trim();
    summary.setAttribute("aria-label", heading ? `Toggle navigation for ${heading}` : "Toggle navigation");
  });
});
