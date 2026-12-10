document.querySelectorAll('summary').forEach((summary) => {
  if (summary.querySelector('.toctree-toggle') && !summary.textContent.trim()) {
    summary.setAttribute('aria-label', 'Toggle navigation section');
  }
});
