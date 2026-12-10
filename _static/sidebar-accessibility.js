function labelSidebarToggles() {
  document.querySelectorAll(".bd-docs-nav li.has-children > details > summary").forEach((summary) => {
    if (summary.textContent.trim() || summary.hasAttribute("aria-label") ||
        summary.hasAttribute("aria-labelledby") || summary.hasAttribute("title")) {
      return;
    }

    const link = summary.parentElement.parentElement.querySelector(":scope > a");
    const title = link && link.textContent.trim();
    if (title) {
      summary.setAttribute("aria-label", `Toggle navigation for ${title}`);
    }
  });
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", labelSidebarToggles);
} else {
  labelSidebarToggles();
}
