(() => {
  document.querySelectorAll('img[data-fallback]').forEach((image) => {
    image.addEventListener('error', () => {
      if (image.dataset.fallbackApplied) {
        image.hidden = true;
        return;
      }

      image.dataset.fallbackApplied = 'true';
      image.src = image.dataset.fallback;
    });
  });
})();
