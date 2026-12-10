(() => {
  const addSidebarSummaryLabels = () => {
    document.querySelectorAll('nav.bd-links details > summary').forEach((summary) => {
      const section = summary.parentElement.parentElement.querySelector(':scope > a');
      const sectionName = section?.textContent.trim();

      if (sectionName && !summary.textContent.trim() && !summary.getAttribute('aria-label')) {
        summary.setAttribute('aria-label', `Toggle ${sectionName} navigation`);
      }
    });
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', addSidebarSummaryLabels);
  } else {
    addSidebarSummaryLabels();
  }
})();
