document.querySelectorAll("summary").forEach((summary) => {
  const labelledBy = summary
    .getAttribute("aria-labelledby")
    ?.split(/\s+/)
    .some((id) => document.getElementById(id)?.textContent.trim());

  if (
    summary.textContent.trim() ||
    summary.getAttribute("aria-label")?.trim() ||
    labelledBy ||
    summary.title.trim()
  ) {
    return;
  }

  const sectionName = summary.closest("li")?.querySelector(":scope > a")?.textContent.trim();
  if (sectionName) {
    summary.setAttribute("aria-label", `Show or hide ${sectionName} navigation`);
  }
});
