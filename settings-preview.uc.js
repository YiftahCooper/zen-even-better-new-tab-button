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
 * 2. Each Corner Size box shows only while its dropdown uses it, and New Tab
 *    Button Highlight (a width) only while the button is kept in view. Sine
 *    checks a row's condition before it adds the row to the page, so on first
 *    opening it shows every conditional row; this applies the conditions (the
 *    same ones, read the way Sine reads them) once the rows exist. Sine's own
 *    observer keeps doing the same afterwards, and when this script is unloaded
 *    the rows keep the display the condition gives.
 *
 * Safe to load twice (the newer copy replaces the older) and removed cleanly when
 * Sine unloads the mod. It writes no preferences.
 */
(() => {
  const KEY = '__evenBetterNewTabSettings';
  window[KEY]?.stop();
  const MOD = '7f126d94-71d0-4c21-9de6-64f933edf185';
  const HTML = 'http://www.w3.org/1999/xhtml';
  // Each conditional row and when it shows (preferences.json's conditions).
  const ROWS = [['btrnewtab-highlight', () => boolPref('btrnewtab.sticky')],
    ['btrtabs-border-radius', () => stringPref('btrtabs.corners') === 'custom'],
    ['btrfolders-border-radius', () => stringPref('btrfolders.corners') === 'custom']];
  const CORNERS = ['borderTopLeftRadius', 'borderTopRightRadius', 'borderBottomRightRadius', 'borderBottomLeftRadius'];
  // What Zen's stylesheets set on the folder icon's SVG parts, copied as computed.
  const ICON_STYLE = ['fill', 'fill-opacity', 'stroke', 'stroke-width', 'stroke-opacity', 'opacity',
    'transform', 'transform-origin', 'transform-box', 'filter', 'stop-color', 'stop-opacity',
    '-moz-context-properties', 'visibility', 'display', 'color'];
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
  // As Sine reads a checkbox condition: unset counts as off.
  const boolPref = name => {
    try { return Services.prefs.getBoolPref(name, false); } catch { return false; }
  };

  const style = el('style');
  style.id = 'ebntb-settings-style';
  style.textContent = `
    [mod-id="${MOD}"] .sineItemPreferenceDialog {
      width: min(640px, calc(100vw - 32px)) !important; min-width: 0 !important;
      max-height: calc(100vh - 32px) !important; overflow-y: auto;
    }
    [mod-id="${MOD}"] .sineItemPreferenceDialogContent {
      width: 100%; min-width: 0; max-width: none;
      > * { box-sizing: border-box; min-width: 0; }
      > hbox { margin-block: 8px; }
      .sineItemPreferenceLabel { min-width: 0; overflow-wrap: anywhere; }
      .sineItemPreferenceLabel::first-line { font-weight: 600; }
      menulist, input { flex: none; width: 220px; max-width: 100%; margin-inline: 0; }
      vbox:has(hr) { border-top: 1px solid color-mix(in srgb, currentColor 18%, transparent); padding: 10px 0 0; margin-top: 14px; }
      vbox > hr { display: none; }
      .separator-label { position: static; transform: none; margin: 0; padding: 0; background: none; color: inherit; font-weight: 600; }
      @media (max-width: 520px) {
        > hbox:not(.sineItemPreferenceCheckbox) { flex-direction: column; align-items: stretch; gap: 4px; }
        menulist, input { width: 100%; }
      }
    }
    #ebntb-preview { display: grid; grid-template-columns: minmax(0, 1fr); box-sizing: border-box; gap: 6px; margin: 2px 0 12px; }
    #ebntb-preview[hidden] { display: none; }
    #ebntb-preview .ebntb-caption { margin: 0; opacity: .8; }
    #ebntb-preview .ebntb-sidebar { position: relative; box-sizing: content-box; padding: 6px; max-width: calc(100% - 14px);
      border: 1px solid color-mix(in srgb, currentColor 18%, transparent); border-radius: 8px; overflow: hidden; }
    #ebntb-preview .ebntb-row { position: relative; margin-block: 2px; }
    #ebntb-preview .ebntb-shape { position: absolute; inset-block: 0; box-sizing: border-box; display: flex;
      align-items: center; gap: 8px; padding-inline: 10px; overflow: hidden; white-space: nowrap; }
    #ebntb-preview .ebntb-plus { justify-content: center; font-size: 18px; line-height: 1; }
    #ebntb-preview .ebntb-icon { flex: none; width: 16px; height: 16px; border-radius: 4px; background: #5f95eb; }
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
      return { left: r.left - strip.left, width: r.width, height: r.height,
        corners: Object.fromEntries(CORNERS.map(c => [c, cs[c]])) };
    };
    const button = [d.getElementById('vertical-tabs-newtab-button'),
      ...d.querySelectorAll('#tabs-newtab-button')].find(visible);
    const tabs = [...d.querySelectorAll('zen-workspace[active="true"] .tabbrowser-tab:not(.zen-essentials-container .tabbrowser-tab) .tab-background')];
    const selected = win.gBrowser?.selectedTab?.querySelector('.tab-background');
    const tab = (tabs.includes(selected) && visible(selected)) ? selected : tabs.find(visible);
    const label = [...d.querySelectorAll('zen-workspace[active="true"] zen-folder > .tab-group-label-container')].find(visible);
    if (!tab) return null;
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
    let folder = null;
    if (label) {
      // Zen draws a folder row's highlight with ::before; its own box sets the height.
      folder = Object.assign(box(label, '::before'), { height: label.getBoundingClientRect().height });
      // The fill and the icon as they are with the pointer on the folder.
      withHover(win, label, () => {
        const cs = win.getComputedStyle(label, '::before');
        folder.background = { backgroundColor: cs.backgroundColor, backgroundImage: cs.backgroundImage };
        folder.icon = folderIcon(win, label);
      });
      // Where the folder's name starts: the text itself, not its box, which
      // also spans the space Zen keeps for the folder icon.
      const text = label.querySelector('.tab-group-label');
      const range = d.createRange();
      if (text) range.selectNodeContents(text);
      const t = text && range.getBoundingClientRect();
      const rtl = win.getComputedStyle(d.documentElement).direction === 'rtl';
      const bounds = label.getBoundingClientRect();
      folder.indent = t?.width ? (rtl ? bounds.right - t.right : t.left - bounds.left) : 10;
      folder.font = text ? win.getComputedStyle(text).font : tabStyle.font;
    }
    return {
      width: strip.width, hover, behind, color: tabStyle.color, font: tabStyle.font,
      expanded: d.documentElement.getAttribute('zen-sidebar-expanded') === 'true',
      button: button && box(button), tab: shape, folder,
    };
  }

  // Reads a folder row as it is while the pointer is on it: :hover is switched on
  // for the reads (with fades turned off so they see the end state) and off
  // again before anything is drawn. Without InspectorUtils it reads the row as is.
  function withHover(win, e, read) {
    const IU = globalThis.InspectorUtils;
    if (!IU?.addPseudoClassLock) return read();
    const d = e.ownerDocument, calm = d.createElementNS(HTML, 'style');
    calm.textContent = 'zen-folder > .tab-group-label-container, zen-folder > .tab-group-label-container::before, zen-folder > .tab-group-label-container::after, zen-folder .tab-group-folder-icon * { transition: none !important; }';
    d.documentElement.appendChild(calm);
    const targets = [e, e.closest('zen-folder')].filter(Boolean);
    try {
      for (const t of targets) IU.addPseudoClassLock(t, ':hover');
      return read();
    } finally {
      for (const t of targets) IU.removePseudoClassLock(t, ':hover');
      calm.remove();
    }
  }

  // Zen's own folder icon: a copy of the sidebar's SVG, each part given the
  // colours and shapes Zen's stylesheets give it there, placed where it sits in
  // the row. The SVG's own offset is in its measured position.
  function folderIcon(win, label) {
    const svg = label.querySelector('.tab-group-folder-icon svg');
    const r = svg?.getBoundingClientRect(), l = label.getBoundingClientRect();
    if (!r?.width) return null;
    const copy = doc.importNode(svg, true);
    const from = [svg, ...svg.querySelectorAll('*')], to = [copy, ...copy.querySelectorAll('*')];
    from.forEach((part, i) => {
      const cs = win.getComputedStyle(part);
      for (const name of ICON_STYLE) to[i].style.setProperty(name, cs.getPropertyValue(name));
    });
    copy.setAttribute('class', 'ebntb-folder-icon');
    Object.assign(copy.style, { position: 'absolute', margin: '0', transform: 'none',
      left: r.left - l.left + 'px', top: r.top - l.top + 'px', width: r.width + 'px', height: r.height + 'px' });
    return copy;
  }

  function row(sidebar, m, part, className, fill) {
    const r = el('div', 'ebntb-row'), s = el('div', 'ebntb-shape ' + className);
    r.style.height = part.height + 'px';
    Object.assign(s.style, { left: part.left + 'px', width: part.width + 'px',
      maxWidth: 'calc(100% + ' + (part.width - m.width) + 'px)', background: fill }, part.corners);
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
    preview.querySelector('.ebntb-caption').textContent = m.button
      ? 'Preview from your sidebar. Zen controls whether the + sits above or below the tabs.'
      : 'Preview from your sidebar. Turn on “Show the new tab button in the tab list” in Zen to see the +.';
    sidebar.replaceChildren();
    Object.assign(sidebar.style, { width: m.width + 'px', color: m.color, font: m.font }, m.behind);
    if (m.button) row(sidebar, m, m.button, 'ebntb-plus', m.hover).textContent = '+';
    const t = row(sidebar, m, m.tab, '', m.tab.background);
    t.append(el('span', 'ebntb-icon'));
    if (m.expanded) t.append(el('span', '', 'Weekly plan'));
    else t.style.justifyContent = 'center';
    if (m.folder && (m.expanded || m.folder.icon)) {
      // The folder's real fill and icon; its name where Zen puts it.
      const f = row(sidebar, m, m.folder, '', 'transparent');
      Object.assign(f.style, m.folder.background ?? {},
        { paddingInlineStart: Math.max(10, m.folder.indent) + 'px', font: m.folder.font });
      if (m.folder.icon) f.append(m.folder.icon);
      if (m.expanded) f.append(el('span', '', 'Reading'));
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
    for (const [id, shows] of ROWS) {
      const r = h.querySelector('#' + id);
      if (r) r.style.display = shows() ? 'flex' : 'none';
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
    const sidebar = el('div', 'ebntb-sidebar');
    sidebar.setAttribute('aria-hidden', 'true');
    preview.append(el('p', 'ebntb-caption'), sidebar);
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
    // The conditional rows keep the display their condition gives now, the same value
    // Sine's own observer sets: nothing older is put back.
    syncRows();
    window.removeEventListener('unload', api.stop);
    if (window[KEY] === api) delete window[KEY];
  } };
  window[KEY] = api;
  window.addEventListener('unload', api.stop, { once: true });
  window.addUnloadListener?.(api.stop);
  mount();
})();
