/* Optional analytics for published experiment pages. */
(() => {
  'use strict';

  const website = '82337312-a898-495b-8918-d1e0b2d31c03';
  const site = 'https://send2mridul.github.io';
  const sitePath = '/beyond-the-benchmark/';
  const experiment = document.body.dataset.experiment;
  if (location.origin !== site || !location.pathname.startsWith(sitePath) ||
      !/^\d{3}(?:-[a-z0-9]+)*$/.test(experiment || '')) return;

  const prefix = 'btb.analytics.v1.';
  const preferenceKey = prefix + 'preference';
  const activityKey = prefix + 'activity';
  const media = new Map([['linkedin', 'social'], ['medium', 'article']]);
  const query = new URLSearchParams(location.search);
  const source = query.get('utm_source');
  const campaign = `experiment-${experiment}`;
  const incoming = media.has(source) && query.get('utm_medium') === media.get(source) &&
    query.get('utm_campaign') === campaign ? source : null;
  const path = location.pathname.replace(/\/index\.html$/, '/');
  const restrictions = navigator.globalPrivacyControl === true || navigator.doNotTrack === '1';
  const pending = new Set();
  let preference = null;
  let canStore = true;
  let activity = { sent: [], campaigns: {} };
  let tracker;
  let choice = 0;
  let roundOne = false;

  try {
    preference = sessionStorage.getItem(preferenceKey);
    const saved = JSON.parse(sessionStorage.getItem(activityKey));
    if (preference === 'yes' && saved && Array.isArray(saved.sent) && saved.campaigns) activity = saved;
  } catch {
    canStore = false;
  }

  function remember() {
    try {
      sessionStorage.setItem(activityKey, JSON.stringify(activity));
      return true;
    } catch {
      canStore = false;
      return false;
    }
  }

  function permitted() {
    return canStore && !restrictions && preference === 'yes';
  }

  function campaignQuery() {
    const selected = incoming || (permitted() ? activity.campaigns[experiment] : null);
    return media.has(selected) ? '?' + new URLSearchParams({
      utm_source: selected, utm_medium: media.get(selected), utm_campaign: campaign,
    }) : '';
  }

  const navigation = Array.from(document.querySelectorAll('a[data-analytics-nav]'), link => [link, new URL(link.href)]);
  function linkCampaign() {
    for (const [link, url] of navigation) {
      if (url.origin === site && url.pathname.startsWith(sitePath)) {
        link.href = url.pathname + campaignQuery() + url.hash;
      }
    }
  }

  function loadTracker() {
    if (!tracker) {
      tracker = new Promise(resolve => {
        const script = document.createElement('script');
        script.src = 'https://cloud.umami.is/script.js';
        script.crossOrigin = 'anonymous';
        script.referrerPolicy = 'no-referrer';
        script.dataset.websiteId = website;
        script.dataset.domains = 'send2mridul.github.io';
        script.dataset.autoTrack = 'false';
        script.dataset.fetchCredentials = 'omit';
        script.onload = () => resolve(window.umami?.track ? window.umami : null);
        script.onerror = () => resolve(null);
        document.head.append(script);
      });
    }
    return tracker;
  }

  function once(key, name) {
    if (!permitted() || activity.sent.includes(key) || pending.has(key)) return;
    const queuedChoice = choice;
    const payload = { website, hostname: location.hostname, url: path + campaignQuery(), tag: 'btb-live' };
    if (name) Object.assign(payload, { name, data: { experiment_id: experiment } });

    function send(api) {
      pending.delete(key);
      if (!api || queuedChoice !== choice || !permitted() || activity.sent.includes(key)) return;
      activity.sent.push(key);
      if (remember()) Promise.resolve(api.track(payload)).catch(() => {});
    }

    pending.add(key);
    if (window.umami?.track) send(window.umami);
    else loadTracker().then(send);
  }

  function event(name) {
    once(`event:${experiment}:${name}`, name);
  }

  function collectPage() {
    if (!permitted()) return;
    if (incoming) {
      activity.campaigns[experiment] = incoming;
      if (!remember()) return;
    }
    once(`view:${path}`);
    if (document.body.dataset.results !== undefined) event('results_viewed');
  }

  const preferences = document.createElement('details');
  preferences.className = 'analytics-settings';
  preferences.open = preference === null && !restrictions;
  preferences.innerHTML = `<summary>Analytics preferences</summary>
    <div>
      <p>If you opt in, Umami counts page views, puzzle starts and completions, results views and source clicks. It uses a rotating hash of your IP address and browser information to estimate visitors. We send campaign labels, never your answers or a user ID. Your choice applies to this tab. <a href="https://umami.is/privacy" referrerpolicy="no-referrer">Umami privacy policy</a></p>
      <div class="analytics-actions">
        <button type="button" data-allow>Allow analytics</button>
        <button type="button" data-decline>Keep analytics off</button>
      </div>
      <p class="analytics-status" role="status"></p>
    </div>`;
  document.querySelector('main').append(preferences);
  const allow = preferences.querySelector('[data-allow]');
  const decline = preferences.querySelector('[data-decline]');
  const status = preferences.querySelector('[role="status"]');

  function showChoice() {
    allow.disabled = restrictions || !canStore || permitted();
    decline.textContent = permitted() ? 'Turn analytics off' : 'Keep analytics off';
    status.textContent = restrictions ? 'Analytics is off because of your browser privacy preference.' :
      !canStore ? 'Analytics is off because this tab cannot save your choice.' :
      permitted() ? 'Analytics is on for this tab.' : 'Analytics is off.';
  }

  function setChoice(value) {
    choice += 1;
    roundOne = false;
    pending.clear();
    preference = value;
    try {
      sessionStorage.setItem(preferenceKey, value);
      if (value === 'no') {
        activity = { sent: [], campaigns: {} };
        sessionStorage.removeItem(activityKey);
      }
    } catch {
      canStore = false;
    }
    collectPage();
    linkCampaign();
    showChoice();
  }

  allow.addEventListener('click', click => {
    if (click.isTrusted && !restrictions && canStore) setChoice('yes');
  });
  decline.addEventListener('click', click => {
    if (click.isTrusted) setChoice('no');
  });

  document.addEventListener('btb:puzzle-answer', ({ detail }) => {
    if (!permitted()) return;
    if (detail === 1) {
      roundOne = true;
      event('experiment_started');
    } else if (detail === 2 && roundOne) {
      event('experiment_completed');
    }
  });
  document.addEventListener('btb:puzzle-reset', () => { roundOne = false; });

  for (const link of document.querySelectorAll('a[data-source-code]')) {
    const sendClick = click => {
      if (click.isTrusted && !click.defaultPrevented) event('source_code_clicked');
    };
    link.addEventListener('click', sendClick);
    link.addEventListener('auxclick', click => { if (click.button === 1) sendClick(click); });
  }

  // Back/forward caching can restore an older document after an opt-out elsewhere.
  window.addEventListener('pageshow', ({ persisted }) => {
    if (!persisted) return;
    try {
      preference = sessionStorage.getItem(preferenceKey);
      activity = JSON.parse(sessionStorage.getItem(activityKey)) || { sent: [], campaigns: {} };
    } catch {
      canStore = false;
    }
    choice += 1;
    roundOne = false;
    linkCampaign();
    showChoice();
  });
  collectPage();
  linkCampaign();
  showChoice();
})();
