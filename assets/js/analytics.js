(() => {
  const loader = document.currentScript;
  const token = loader?.dataset.analyticsToken;
  const hostname = loader?.dataset.analyticsHost;
  const state = document.documentElement.dataset;

  // Local previews and other hosts must not contribute to the public site's data.
  if (!token || location.protocol !== 'https:' || location.hostname !== hostname) {
    state.analyticsState = 'inactive';
    return;
  }

  const key = 'heeyeon-portfolio.analytics-excluded';
  const url = new URL(location.href);
  const action = url.searchParams.get('analytics');
  let excluded = false;
  let saved = true;
  try {
    excluded = localStorage.getItem(key) === '1';
  } catch {
    saved = false;
  }

  if (action === 'off' || action === 'on' || action === 'status') {
    if (action !== 'status') {
      excluded = action === 'off';
      try {
        if (excluded) localStorage.setItem(key, '1');
        else localStorage.removeItem(key);
        saved = true;
      } catch {
        saved = false;
      }
    }

    state.analyticsState = excluded ? 'excluded' : 'preferences';
    const notice = document.createElement('aside');
    notice.className = 'analytics-preference';
    notice.setAttribute('role', 'status');
    const message = document.createElement('p');
    message.textContent = saved
      ? (excluded
        ? 'Your visits from this browser are excluded from analytics.'
        : 'Your future visits from this browser will be included in analytics.')
      : 'Analytics are off for this page. This browser could not save your preference; use the exclusion link each time.';
    const dismiss = document.createElement('button');
    dismiss.type = 'button';
    dismiss.textContent = 'Dismiss';
    dismiss.addEventListener('click', () => notice.remove());
    notice.append(message, dismiss);
    document.body.append(notice);

    // Do not pass this browser-specific choice along when sharing the page URL.
    url.searchParams.delete('analytics');
    try {
      history.replaceState(history.state, '', url.pathname + url.search + url.hash);
    } catch { /* The preference still works if URL cleanup is unavailable. */ }
    // Changing or checking a preference is not a page view.
    return;
  }

  if (excluded) {
    state.analyticsState = 'excluded';
    return;
  }

  const beacon = document.createElement('script');
  beacon.type = 'module';
  beacon.src = 'https://static.cloudflareinsights.com/beacon.min.js';
  beacon.setAttribute('data-cf-beacon', JSON.stringify({token}));
  document.body.append(beacon);
  state.analyticsState = 'enabled';
})();
