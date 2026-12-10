document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("li.has-children > details > summary").forEach((summary) => {
    if (summary.textContent.trim() || summary.getAttribute("aria-label")?.trim() ||
        summary.getAttribute("aria-labelledby")?.trim() || summary.getAttribute("title")?.trim()) {
      return;
    }

    const link = summary.parentElement.previousElementSibling;
    if (link && link.matches("a.reference") && link.textContent.trim()) {
      summary.setAttribute("aria-label", `Toggle navigation for ${link.textContent.trim()}`);
    }
  });
});
