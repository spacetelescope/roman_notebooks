function nameNavigationToggles() {
  document.querySelectorAll("li.has-children > details > summary").forEach((summary) => {
    if (summary.textContent.trim() || summary.hasAttribute("aria-label") ||
        summary.hasAttribute("aria-labelledby") || summary.hasAttribute("title")) {
      return;
    }

    const link = summary.parentElement.previousElementSibling;
    if (link && link.matches("a.reference") && link.textContent.trim()) {
      summary.setAttribute("aria-label", `Toggle ${link.textContent.trim()} navigation`);
    }
  });
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", nameNavigationToggles);
} else {
  nameNavigationToggles();
}
