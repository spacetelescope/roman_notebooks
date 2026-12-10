function labelEmptySidebarSummaries() {
  document.querySelectorAll(".bd-sidenav li > details > summary").forEach((summary) => {
    if (
      summary.textContent.trim() ||
      summary.hasAttribute("aria-label") ||
      summary.hasAttribute("aria-labelledby") ||
      summary.hasAttribute("title")
    ) {
      return;
    }

    const link = summary.closest("li")?.querySelector(":scope > a");
    const sectionName = link?.textContent.trim();
    if (sectionName) {
      summary.setAttribute("aria-label", `Toggle ${sectionName} navigation`);
    }
  });
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", labelEmptySidebarSummaries);
} else {
  labelEmptySidebarSummaries();
}
