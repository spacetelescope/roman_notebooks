function labelNavigationToggles() {
  document.querySelectorAll("li.has-children > details > summary").forEach((summary) => {
    const link = summary.parentElement.previousElementSibling;
    if (
      link && link.matches("a.reference") && link.textContent.trim() &&
      !summary.textContent.trim() && !summary.getAttribute("aria-label") &&
      !summary.hasAttribute("aria-labelledby") && !summary.getAttribute("title")
    ) {
      summary.setAttribute("aria-label", `Toggle navigation for ${link.textContent.trim()}`);
    }
  });
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", labelNavigationToggles);
} else {
  labelNavigationToggles();
}
