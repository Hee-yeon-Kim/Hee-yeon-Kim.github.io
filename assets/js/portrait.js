// Hover and keyboard focus preview the VR portrait. Tap/click pins the alternative.
document.querySelectorAll('.portrait-switch').forEach(button => {
  button.addEventListener('click', () => {
    const active = button.getAttribute('aria-pressed') !== 'true';
    button.setAttribute('aria-pressed', String(active));
    button.setAttribute('aria-label', active ? 'Show regular portrait' : 'Show portrait wearing a VR headset');
  });
  button.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
      button.setAttribute('aria-pressed', 'false');
      button.setAttribute('aria-label', 'Show portrait wearing a VR headset');
      button.blur();
    }
  });
});
