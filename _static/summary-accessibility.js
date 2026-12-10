document.querySelectorAll("summary").forEach((summary) => {
  if (
    !summary.textContent.trim() &&
    !summary.hasAttribute("aria-label") &&
    !summary.hasAttribute("aria-labelledby") &&
    !summary.hasAttribute("title")
  ) {
    summary.setAttribute("aria-label", "Toggle subsection navigation");
  }
});
