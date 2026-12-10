(() => {
  const labelDisclosureSummaries = () => {
    document.querySelectorAll(".bd-sidenav details > summary").forEach((summary) => {
      if (summary.textContent.trim() || summary.getAttribute("aria-label")?.trim()) {
        return;
      }

      const sectionLink = summary.parentElement.previousElementSibling;
      const sectionName = sectionLink?.textContent.trim();

      if (sectionName) {
        summary.setAttribute("aria-label", `Toggle ${sectionName} section`);
      }
    });
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", labelDisclosureSummaries, { once: true });
  } else {
    labelDisclosureSummaries();
  }
})();
