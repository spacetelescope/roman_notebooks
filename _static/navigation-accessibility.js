function labelNavigationToggles() {
  document.querySelectorAll(".bd-docs-nav li.has-children > details > summary").forEach((summary) => {
    if (summary.textContent.trim() || summary.hasAttribute("aria-label") ||
        summary.hasAttribute("aria-labelledby") || summary.hasAttribute("title")) {
      return;
    }

    const section = summary.parentElement.previousElementSibling;
    const name = section && section.textContent.trim();
    summary.setAttribute("aria-label", name ? `Toggle ${name} navigation` : "Toggle navigation section");
  });
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", labelNavigationToggles);
} else {
  labelNavigationToggles();
}
