document
  .querySelectorAll(".bd-sidenav li.has-children > details > summary")
  .forEach((summary) => {
    const link = summary.closest("li")?.querySelector(":scope > a");
    const label = link?.textContent.trim();

    if (label) {
      summary.setAttribute("aria-label", label);
    }
  });
