document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("li.has-children > a.reference + details > summary").forEach((summary) => {
    if (summary.textContent.trim() || summary.hasAttribute("aria-label") ||
        summary.hasAttribute("aria-labelledby") || summary.hasAttribute("title")) {
      return;
    }

    const section = summary.parentElement.previousElementSibling.textContent.trim();
    if (section) {
      summary.setAttribute("aria-label", `Toggle navigation for ${section}`);
    }
  });
});
