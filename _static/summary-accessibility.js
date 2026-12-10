document
  .querySelectorAll("nav.bd-docs-nav li.has-children > details > summary")
  .forEach((summary) => {
    if (summary.textContent.trim() || summary.getAttribute("aria-label")) {
      return;
    }

    const link = summary.parentElement.previousElementSibling;
    const label = link?.textContent.trim();

    if (label) {
      summary.setAttribute("aria-label", `Show or hide pages under ${label}`);
    }
  });
