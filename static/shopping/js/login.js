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

  const toggle = document.querySelector('[data-password-toggle]');
  if (!toggle) return;

  const password = document.getElementById(toggle.getAttribute('aria-controls'));
  if (!password) return;

  toggle.addEventListener('click', () => {
    const showPassword = password.type === 'password';
    password.type = showPassword ? 'text' : 'password';
    toggle.textContent = showPassword ? 'Hide' : 'Show';
    toggle.setAttribute(
      'aria-label',
      showPassword ? 'Hide password' : 'Show password',
    );
    password.focus();
  });
})();
