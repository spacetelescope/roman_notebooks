(() => {
  const labelEmptyTocSummaries = () => {
    document
      .querySelectorAll(".toctree-l1.has-children > details > summary")
      .forEach((summary) => {
        if (
          summary.textContent.trim() ||
          summary.getAttribute("aria-label")?.trim()
        ) {
          return;
        }

        const label = summary
          .closest("li")
          ?.querySelector(":scope > a")
          ?.textContent.trim();

        if (label) {
          summary.setAttribute("aria-label", `Toggle ${label} section`);
        }
      });
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", labelEmptyTocSummaries, {
      once: true,
    });
  } else {
    labelEmptyTocSummaries();
  }
})();
