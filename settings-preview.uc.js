/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at https://mozilla.org/MPL/2.0/. */
/* Runs in Sine's settings page (about:preferences), not in browser windows.
 *
 * 1. A live preview at the top of this mod's settings: the + button as when you
 *    point at it, a tab and a folder. Each shape is copied from the real sidebar
 *    of the most recent Zen window (size, inset, corners, colours, and the
 *    background behind the sidebar), so it shows
 *    exactly what the settings do there, and it redraws when a setting changes.
 *    With no measurable sidebar (no window, sidebar hidden) it stays hidden.
 * 2. Each Corner Size box shows only while its dropdown is on Custom. Sine checks
 *    a row's condition before it adds the row to the page, so on first opening
 *    it shows every conditional row; this applies the condition once the rows
 *    exist. Sine's own observer keeps doing the same afterwards.
 *
 * Safe to load twice (the newer copy replaces the older) and removed cleanly when
 * Sine unloads the mod. It writes no preferences.
 */
(() => {
  const KEY = '__evenBetterNewTabSettings';
  window[KEY]?.stop();
  const MOD = '7f126d94-71d0-4c21-9de6-64f933edf185';
  const HTML = 'http://www.w3.org/1999/xhtml';
  const SIZE_ROWS = [['btrnewtab-border-radius', 'btrnewtab.highlight'],
    ['btrtabs-border-radius', 'btrtabs.corners'], ['btrfolders-border-radius', 'btrfolders.corners']];
  const WATCHED = ['btrnewtab.', 'btrtabs.', 'btrfolders.', 'zen.view.', 'zen.tabs.',
    'browser.theme.', 'ui.systemUsesDarkTheme'];
  const doc = document;
  let stopped = false, preview = null, frame = 0, timer = 0;

  const el = (tag, className, text) => {
    const e = doc.createElementNS(HTML, tag);
    if (className) e.className = className;
    if (text) e.textContent = text;
    return e;
  };
  const host = () => doc.querySelector(`[mod-id="${MOD}"] .sineItemPreferenceDialogContent`);
  const stringPref = name => {
    try { return Services.prefs.getStringPref(name, ''); } catch { return ''; }
  };

  const style = el('style');
  style.id = 'ebntb-settings-style';
  style.textContent = `
    #ebntb-preview { display: grid; gap: 6px; margin: 2px 0 12px; }
    #ebntb-preview[hidden] { display: none; }
    #ebntb-preview .ebntb-caption { margin: 0; opacity: .8; }
    #ebntb-preview .ebntb-sidebar { position: relative; box-sizing: content-box; padding: 6px 4px;
      border: 1px solid color-mix(in srgb, currentColor 18%, transparent); border-radius: 8px; overflow: hidden; }
    #ebntb-preview .ebntb-row { position: relative; margin-block: 2px; }
    #ebntb-preview .ebntb-shape { position: absolute; inset-block: 0; box-sizing: border-box; display: flex;
      align-items: center; gap: 8px; padding-inline: 10px; overflow: hidden; white-space: nowrap; }
    #ebntb-preview .ebntb-plus { justify-content: center; font-size: 18px; line-height: 1; }
    #ebntb-preview .ebntb-icon { flex: none; width: 16px; height: 16px; border-radius: 4px; background: #5f95eb; }
    #ebntb-preview .ebntb-folder-icon { flex: none; width: 14px; height: 11px; border: 1.5px solid currentColor;
      border-radius: 2px; opacity: .8; }
  `;
  doc.documentElement.appendChild(style);

  // The shapes of the real sidebar, relative to the tab strip's left edge.
  function measure() {
    const win = Services.wm.getMostRecentWindow('navigator:browser');
    const d = win?.document;
    const strip = d?.getElementById('tabbrowser-tabs')?.getBoundingClientRect();
    if (!strip?.width) return null;
    const visible = e => e && e.getBoundingClientRect().width > 0;
    const box = (e, pseudo) => {
      const r = e.getBoundingClientRect(), cs = win.getComputedStyle(e, pseudo);
      return { left: r.left - strip.left, width: r.width, height: r.height, radius: cs.borderTopLeftRadius };
    };
    const button = [d.getElementById('vertical-tabs-newtab-button'),
      ...d.querySelectorAll('#tabs-newtab-button')].find(visible);
    const tabs = [...d.querySelectorAll('zen-workspace[active="true"] .tabbrowser-tab:not(.zen-essentials-container .tabbrowser-tab) .tab-background')];
    const selected = win.gBrowser?.selectedTab?.querySelector('.tab-background');
    const tab = (tabs.includes(selected) && visible(selected)) ? selected : tabs.find(visible);
    const label = [...d.querySelectorAll('zen-workspace[active="true"] zen-folder > .tab-group-label-container')].find(visible);
    if (!button || !tab) return null;
    // The hover colour of the button, as the stylesheet sets it.
    const probe = d.createElementNS(HTML, 'div');
    probe.style.cssText = 'position:absolute;width:0;height:0;background:var(--toolbarbutton-background-color-hover, var(--toolbarbutton-hover-background))';
    d.getElementById('tabbrowser-tabs').appendChild(probe);
    const hover = win.getComputedStyle(probe).backgroundColor;
    probe.remove();
    const tabStyle = win.getComputedStyle(tab.closest('.tabbrowser-tab'));
    // What shows behind the sidebar: Zen's background layer (its colour, and the
    // workspace gradient when there is one), else the window's own colour.
    const layer = d.getElementById('zen-browser-background');
    const after = layer && win.getComputedStyle(layer, '::after');
    const clear = c => !c || /^rgba\(.*, 0\)$|^transparent$/.test(c);
    const behind = after && !clear(after.backgroundColor)
      ? { backgroundColor: after.backgroundColor, backgroundImage: after.backgroundImage }
      : { backgroundColor: [d.getElementById('zen-main-app-wrapper'), d.documentElement]
          .map(e => e && win.getComputedStyle(e).backgroundColor).find(c => !clear(c)) ?? '', backgroundImage: 'none' };
    const shape = box(tab);
    shape.background = win.getComputedStyle(tab).backgroundColor;
    if (/^rgba\(.*, 0\)$|^transparent$/.test(shape.background)) shape.background = hover;
    return {
      width: strip.width, hover, behind, color: tabStyle.color, font: tabStyle.font,
      button: box(button), tab: shape,
      folder: label ? Object.assign(box(label, '::before'), { label: box(label) }) : null,
    };
  }

  function row(sidebar, m, part, className, fill) {
    const r = el('div', 'ebntb-row'), s = el('div', 'ebntb-shape ' + className);
    r.style.height = part.height + 'px';
    Object.assign(s.style, { left: part.left + 'px', width: part.width + 'px', borderRadius: part.radius, background: fill });
    r.appendChild(s);
    sidebar.appendChild(r);
    return s;
  }

  function draw() {
    if (stopped || !preview) return;
    let m = null;
    try { m = measure(); } catch { m = null; }
    preview.hidden = !m;
    if (!m) return;
    const sidebar = preview.querySelector('.ebntb-sidebar');
    sidebar.replaceChildren();
    Object.assign(sidebar.style, { width: m.width + 'px', color: m.color, font: m.font }, m.behind);
    row(sidebar, m, m.button, 'ebntb-plus', m.hover).textContent = '+';
    const t = row(sidebar, m, m.tab, '', m.tab.background);
    t.append(el('span', 'ebntb-icon'), el('span', '', 'Weekly plan'));
    if (m.folder) {
      // Zen draws a folder row's highlight with ::before; its own box sets the height.
      const f = row(sidebar, m, { ...m.folder, height: m.folder.label.height }, '', m.hover);
      f.append(el('span', 'ebntb-folder-icon'), el('span', '', 'Reading'));
    }
  }

  // After a setting changes: at once, and again when Sine has rebuilt its size
  // variables. Timers, not animation frames, so it also redraws while the page
  // is in a background tab.
  function schedule() {
    if (stopped) return;
    syncRows();
    clearTimeout(frame); clearTimeout(timer);
    frame = setTimeout(draw, 0);
    timer = setTimeout(draw, 400);
  }

  function syncRows() {
    const h = host();
    if (!h) return;
    for (const [id, pref] of SIZE_ROWS) {
      const r = h.querySelector('#' + id);
      if (r) r.style.display = stringPref(pref) === 'custom' ? 'flex' : 'none';
    }
  }

  function mount() {
    if (stopped) return;
    const h = host();
    if (!h || !h.querySelector('#btrtabs-corners')) return;
    syncRows();
    if (preview?.isConnected) return;
    preview = el('div');
    preview.id = 'ebntb-preview';
    preview.setAttribute('aria-hidden', 'true');
    preview.append(el('p', 'ebntb-caption', 'Preview from your sidebar, at real size. The + button and a folder show the highlight you see when you point at them.'),
      el('div', 'ebntb-sidebar'));
    h.prepend(preview);
    schedule();
  }

  const observer = new MutationObserver(records => {
    if (records.some(r => r.type === 'attributes')) schedule();
    mount();
  });
  observer.observe(doc.documentElement, { childList: true, subtree: true, attributes: true, attributeFilter: ['open'] });
  const prefObserver = { observe: schedule };
  // The sidebar may have changed (width, theme) while the page was in the background.
  const dark = window.matchMedia('(prefers-color-scheme: dark)');
  window.addEventListener('focus', schedule);
  doc.addEventListener('visibilitychange', schedule);
  dark.addEventListener('change', schedule);
  for (const prefix of WATCHED) Services.prefs.addObserver(prefix, prefObserver);

  const api = { stop() {
    if (stopped) return;
    stopped = true;
    observer.disconnect();
    for (const prefix of WATCHED) Services.prefs.removeObserver(prefix, prefObserver);
    clearTimeout(frame); clearTimeout(timer);
    window.removeEventListener('focus', schedule);
    dark.removeEventListener('change', schedule);
    doc.removeEventListener('visibilitychange', schedule);
    preview?.remove(); style.remove();
    window.removeEventListener('unload', api.stop);
    if (window[KEY] === api) delete window[KEY];
  } };
  window[KEY] = api;
  window.addEventListener('unload', api.stop, { once: true });
  window.addUnloadListener?.(api.stop);
  mount();
})();
