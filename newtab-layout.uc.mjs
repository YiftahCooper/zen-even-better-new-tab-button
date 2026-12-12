/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at https://mozilla.org/MPL/2.0/. */
/* Gecko needs author-origin ::part sizing for the native shadow slot.
 * Section scrolling keeps native input behavior through the shared support below.
 * No tabs, folders, or native methods are changed by this module. The only
 * preferences it writes are this mod's own dropdowns, once, in migrateSettings(),
 * which also shows the new values in an open Sine settings page.
 */
(() => {
  try { migrateSettings(globalThis.Services?.prefs); } catch (error) { console.error(error); }
  const key = "__evenBetterNewTabSlotSizing";
  window[key]?.destroy();
  const sticky = '(-moz-pref("zen.tabs.vertical")) and (-moz-pref("btrnewtab.sticky")) and (-moz-pref("zen.tabs.show-newtab-vertical"))';
  const query = sticky + ' and (-moz-pref("zen.view.show-newtab-button-top"))';
  const style = document.createElementNS('http://www.w3.org/1999/xhtml', 'style');
  style.id = "even-better-new-tab-slot-sizing";
  style.textContent = `@media ${query} {
    #tabbrowser-arrowscrollbox > zen-workspace[active="true"] >
    arrowscrollbox.workspace-arrowscrollbox::part(items-wrapper) { min-height: 0 !important; }
  }`;
  document.documentElement.appendChild(style);
  let release, stopEssentials, startupFrame = 0, alive = true;
  const owner = { destroy() {
    if (!alive) return;
    alive = false;
    cancelAnimationFrame(startupFrame);
    stopEssentials?.(); release?.(); style.remove();
    window.removeEventListener('unload', owner.destroy);
    if (window[key] === owner) delete window[key];
  }};
  window[key] = owner;
  const media = window.matchMedia(query);
  release = acquireSectionScrolling(owner, media);
  if (typeof window.addUnloadListener === 'function') window.addUnloadListener(owner.destroy);
  else window.addEventListener('unload', owner.destroy, {once: true});

  // Gecko can retain the anchor's pre-restoration coordinates even after the
  // pinned section has grown. Reconstruct only this button's frame if its
  // rendered position is still wrong after native startup and layout settle.
  const ready = window.gZenStartup?.promiseInitialized
    ?? window.gZenWorkspaces?.promiseInitialized ?? Promise.resolve();
  ready.then(() => {
    if (!alive) return;
    stopEssentials = watchEssentials();
    startupFrame = requestAnimationFrame(() => {
      startupFrame = requestAnimationFrame(repairStartupAnchor);
    });
  }, () => {});

  function watchEssentials() {
    const tabs = document.getElementById('tabbrowser-tabs');
    if (!tabs || typeof ResizeObserver === 'undefined') return;
    const enabled = window.matchMedia(sticky);
    // The same grid can sit above the workspace or in a different containing
    // block below it (SuperPins). In both cases use the actual tab area.
    const size = '--btrnewtab-list-height';
    // Moving an already selected tab between lists does not fire TabSelect.
    const events = ['TabSelect', 'TabAddedToEssentials', 'TabRemovedFromEssentials', 'TabPinned', 'TabUnpinned'];
    let frame = 0;
    function reveal(event) {
      const tab = gBrowser.selectedTab;
      const moved = event && event.type !== 'TabSelect';
      // Expanding a Glance also pins it, before the row has its final height.
      // Let the folder finish opening and revealing that row itself.
      if (!enabled.matches || !tab || tab.hasAttribute('zen-glance-tab')) return;
      if (moved ? event.target !== tab : !tab.hasAttribute('zen-essential')) return;
      cancelAnimationFrame(frame);
      let moveStarted;
      frame = requestAnimationFrame(function afterMove(now) {
        if (!alive || !enabled.matches || tab !== gBrowser.selectedTab || !tab.isConnected || tab.closing) return;
        // A pin or unpin can leave a temporary translateY on the tab. Revealing
        // that position scrolls the list the wrong way. Stop waiting if another
        // stylesheet or script keeps the transform past Zen's short animation.
        if (moved && tab.style?.transform?.startsWith('translateY(')) {
          moveStarted ??= now;
          if (now - moveStarted < 300) {
            frame = requestAnimationFrame(afterMove);
            return;
          }
        }
        if (tab.hasAttribute('zen-essential')) {
          const grid = tab.closest('.zen-essentials-container:not([hidden="true"])');
          if (!grid || grid.scrollHeight <= grid.clientHeight) return;
        } else if (!moved || !tab.getBoundingClientRect().height) return;
        const animate = moveStarted !== undefined && !window.gReduceMotion;
        tab.scrollIntoView({block: 'nearest', inline: 'nearest', behavior: animate ? 'smooth' : 'instant'});
      });
    }
    const observer = new ResizeObserver(([entry]) => {
      if (!alive || !enabled.matches) return;
      tabs.style.setProperty(size, entry.contentRect.height + 'px');
      reveal();
    });
    function stop() {
      observer.disconnect();
      tabs.style.removeProperty(size);
      cancelAnimationFrame(frame);
      for (const type of events) window.removeEventListener(type, reveal);
    }
    function update() {
      if (!enabled.matches) return stop();
      observer.observe(tabs);
      for (const type of events) window.addEventListener(type, reveal);
    }
    update();
    enabled.addEventListener('change', update);
    return () => {
      enabled.removeEventListener('change', update);
      stop();
    };
  }

  function repairStartupAnchor() {
    startupFrame = 0;
    if (!alive || !media.matches) return;
    const button = document.getElementById('vertical-tabs-newtab-button');
    const normal = document.querySelector('#tabbrowser-arrowscrollbox > zen-workspace[active="true"] .zen-workspace-normal-tabs-section');
    if (!button || !normal || document.activeElement === button) return;
    const style = getComputedStyle(button);
    if (style.position !== 'absolute' || style.positionAnchor !== '--btrnewtab-active-normal') return;
    const b = button.getBoundingClientRect(), n = normal.getBoundingClientRect();
    const margin = parseFloat(style.marginBlockEnd);
    const expectedTop = n.top - b.height - margin;
    if (!b.height || !n.height || !Number.isFinite(expectedTop)
        || Math.abs(b.top - expectedTop) <= 1) return;
    const attribute = 'btrnewtab-rebuild-frame';
    if (button.hasAttribute(attribute)) return;
    try {
      button.setAttribute(attribute, '');
      button.getBoundingClientRect(); // Flush removal before restoring the frame.
    } finally {
      button.removeAttribute(attribute);
    }
  }
// 1.0.8 replaced the checkbox-and-size pairs with one dropdown per thing. This
// carries a choice made in 1.0.7 over to the new dropdowns, then clears the old
// checkboxes so the original rules that read them stay idle. It never writes a
// corner size: every size box keeps what the user typed, used or not, and Sine's
// size variables (built before this runs) stay right.
// 1.0.9: the New Tab Button's highlight always takes its corners from Tab
// Corners, so New Tab Button Highlight only picks its width. 1.0.8's two Custom
// Corners choices become their width (Wide, or As Wide as Tabs); 1.0.7's own
// button corners did not change the width, and its Zen-style highlight did.
// The old checkboxes decide. Sine writes each dropdown's default as soon as its
// settings page is built, which can happen before this runs, so a dropdown that
// holds its default is overwritten. A dropdown that holds anything else was set
// by the user in 1.0.8 and is kept. Nothing is cleared before it has been
// carried over, and once the old checkboxes are gone there is nothing left to
// do, so it is safe in every window and on every load.
function migrateSettings(prefs) {
  if (!prefs) return;
  const written = new Map();
  const write = (name, value) => { prefs.setStringPref(name, value); written.set(name, value); };
  const set = name => prefs.prefHasUserValue(name);
  const on = name => set(name) && prefs.getBoolPref(name, false);
  const fresh = (name, fallback) => !set(name) || prefs.getStringPref(name, fallback) === fallback;
  const PRESETS = new Map([['0', '0px'], ['0px', '0px'], ['4px', '4px'], ['8px', '8px']]);
  for (const kind of ['btrtabs', 'btrfolders']) {
    const old = kind + '.enable-border-radius', next = kind + '.corners';
    if (!set(old)) continue;
    if (on(old) && fresh(next, 'zen')) {
      const size = prefs.getStringPref(kind + '.border-radius', '8px').trim();
      write(next, PRESETS.get(size) ?? 'custom');
    }
    prefs.clearUserPref(old);
  }
  // 1.0.7's New Tab Button: Zen's narrower highlight (zen-hover) was the tabs'
  // width; its own corners (custom) left the width alone.
  const custom = 'btrnewtab.enable-border-radius', zen = 'btrnewtab.zen-hover';
  if (set(custom) || set(zen)) {
    if (on(zen) && fresh('btrnewtab.highlight', 'wide')) write('btrnewtab.highlight', 'tabs');
    prefs.clearUserPref(custom);
    prefs.clearUserPref(zen);
  }
  // 1.0.8's Custom Corners choices: their width; the corners now follow the tabs.
  const WIDTH = { custom: 'wide', 'tabs-custom': 'tabs' };
  const highlight = set('btrnewtab.highlight') ? prefs.getStringPref('btrnewtab.highlight', '') : '';
  if (WIDTH[highlight]) write('btrnewtab.highlight', WIDTH[highlight]);
  try { showInOpenSettings(written); } catch (error) { console.error(error); }
}

// Sine's settings page sets the value a dropdown shows only when it builds the
// page; it does not follow later changes. Mods are usually updated from that
// page, so it is often open when the migration runs. Show the new values there
// at once: the label and value as Sine sets them, and, because the menu is
// already on the page (Sine sets those before it attaches the menu, when the
// menu picks its item), the selected item too. This
// happens before the script can be loaded again, so a second load straight
// after, which finds nothing left to migrate, can't lose it.
function showInOpenSettings(written) {
  const wm = globalThis.Services?.wm;
  if (!written.size || typeof wm?.getEnumerator !== 'function') return;
  const docs = [];
  for (const win of wm.getEnumerator(null)) {
    if (win.document) docs.push(win.document);
    for (const browser of win.gBrowser?.browsers ?? []) {
      try { if (browser.contentDocument) docs.push(browser.contentDocument); } catch {}
    }
  }
  for (const doc of docs) {
    for (const [name, value] of written) {
      const list = doc.getElementById?.(name.replaceAll('.', '-'))?.querySelector('menulist');
      const item = list && [...list.querySelectorAll('menuitem')].find(i => i.getAttribute('value') === value);
      if (!item) continue;
      list.setAttribute('label', item.getAttribute('label'));
      list.setAttribute('value', value);
      list.selectedItem = item;
    }
  }
}

// Both mods share one set of listeners; unloading either keeps the other alive.
// The native selection reveal is gated on the outer scroller overflowing, which
// is false once these mods use section scrollers. No keyboard/drop handlers are
// replaced, and all actual selection, grouping and dropping remains native.
// Version 4 waits for a folded selection and animates returns to pins. Each mod ships a
// copy, so a newer copy takes over an older one whichever mod loads first.
function acquireSectionScrolling(owner, media) {
  const key = '__zenSectionScrollRepair', version = 4;
  let shared = window[key];
  if (shared && !(shared.version >= version)) {
    const previous = shared, moved = [...previous.owners];
    for (const [old] of moved) previous.release(old);
    shared = create();
    for (const [old, query] of moved) shared.owners.set(old, query);
    // The older mod still holds the old object; route its unload here.
    previous.release = old => shared.release(old);
  } else if (!shared) shared = create();
  shared.owners.set(owner, media);
  return () => shared.release(owner);

  function create() {
    const PINNED = 'zen-workspace[active="true"] .zen-workspace-pinned-tabs-section';
    const NORMAL = '#tabbrowser-arrowscrollbox > zen-workspace[active="true"] .zen-workspace-normal-tabs-section';
    // Edge strip in px; speed in px per ms, rising with depth into the strip.
    const EDGE = 48, SLOW = .25, FAST = 1.6;
    const rate = depth => SLOW + (FAST - SLOW) * Math.min(1, depth) ** 2;
    const owners = new Map();
    let revealFrame = 0, dragFrame = 0, dragPane = null, dragSpeed = 0, lastTime = 0;
    const active = () => [...owners.values()].some(query => query.matches);
    const reveal = event => {
      if (!active()) return;
      // Zen can load the address into an existing blank tab. There is no
      // TabSelect in that case. An older prompt can finish after a newer one.
      const confirmed = event.type === 'ZenURLBarClosed';
      if (confirmed && (!event.detail?.onElementPicked ||
          window.gZenUIManager?._isOwner?.(event.detail.closeSeq) === false)) return;
      const target = event.type === 'focusin'
        ? event.target.closest?.('tab, .tab-group-label-container')
        : gBrowser.selectedTab;
      if (!target?.closest('zen-workspace[active="true"] .zen-workspace-tabs-section')) return;
      cancelAnimationFrame(revealFrame);
      const frame = requestAnimationFrame(() => {
        // Ctrl+Tab can select a collapsed row while it is still zero pixels tall.
        const selecting = event.type === 'TabSelect';
        const opening = (selecting || event.type === 'focusin') && target.group && target.getAnimations?.()
          .find(a => a.effect?.getKeyframes?.().some(key => key.height !== undefined));
        const show = () => {
          if (revealFrame !== frame) return; // A newer focus or selection took priority.
          revealFrame = 0;
          if ((selecting || confirmed) && target !== gBrowser.selectedTab) return;
          if (active() && target.isConnected && target.getBoundingClientRect().height) {
            // Zen selects the successor before marking the old tab closing.
            const returning = selecting && event.detail?.previousTab?.closing
              && (target.pinned || target.group?.localName === 'zen-folder');
            const animate = (opening || returning) && !window.gReduceMotion;
            target.scrollIntoView({block: 'nearest', inline: 'nearest', behavior: animate ? 'smooth' : 'instant'});
          }
        };
        if (opening) void opening.finished.then(show, () => {});
        else show();
      });
      revealFrame = frame;
    };
    const stopDrag = () => {
      cancelAnimationFrame(dragFrame);
      dragFrame = 0; dragPane = null; dragSpeed = 0; lastTime = 0;
    };
    const atLimit = (pane, speed) => speed < 0 ? pane.scrollTop <= 0
      : pane.scrollTop + pane.clientHeight >= pane.scrollHeight - 1;
    const tick = now => {
      dragFrame = 0;
      if (!active() || !dragPane?.isConnected || atLimit(dragPane, dragSpeed)) { stopDrag(); return; }
      const elapsed = lastTime ? Math.min(now - lastTime, 50) : 16;
      lastTime = now;
      dragPane.scrollTop += dragSpeed * elapsed;
      dragFrame = requestAnimationFrame(tick);
    };
    const overflows = pane => pane.scrollHeight > pane.clientHeight;
    // Returns [pane, speed] for a drag at an overflowing section's top or bottom
    // strip, or just above the ordinary list (the New Tab row or the separator,
    // where the pointer lands when moving tabs up), otherwise null.
    const edgeScroll = event => {
      const x = event.clientX, y = event.clientY, target = event.target;
      const pane = target?.closest?.(PINNED) || target?.closest?.(NORMAL);
      if (pane) {
        if (!overflows(pane)) return null;
        const r = pane.getBoundingClientRect(), edge = Math.min(EDGE, r.height / 3);
        if (x < r.left || x > r.right || y < r.top || y > r.bottom) return null;
        if (y < r.top + edge) return [pane, -rate((r.top + edge - y) / edge)];
        if (y > r.bottom - edge) return [pane, rate((y - r.bottom + edge) / edge)];
        return null;
      }
      const normal = document.querySelector?.(NORMAL);
      if (!normal || !overflows(normal) || normal.scrollTop <= 0) return null;
      const r = normal.getBoundingClientRect();
      return x >= r.left && x <= r.right && y < r.top && y >= r.top - EDGE
        ? [normal, -FAST] : null;
    };
    const dragOver = event => {
      const scroll = active() && event.dataTransfer?.types.length ? edgeScroll(event) : null;
      if (!scroll) { stopDrag(); return; }
      [dragPane, dragSpeed] = scroll;
      if (!dragFrame) dragFrame = requestAnimationFrame(tick);
    };
    // dragover recomputes the zone; only leaving the window needs a stop here.
    const dragLeave = event => { if (dragPane && !event.relatedTarget) stopDrag(); };
    const events = [['TabSelect', reveal], ['focusin', reveal], ['resize', reveal],
      ['ZenURLBarClosed', reveal],
      ['dragover', dragOver], ['dragleave', dragLeave], ['drop', stopDrag],
      ['dragend', stopDrag], ['blur', stopDrag]];
    for (const [name, fn] of events) window.addEventListener(name, fn, true);
    const created = { version, owners, release(owner) {
      owners.delete(owner);
      if (owners.size) return;
      cancelAnimationFrame(revealFrame); stopDrag();
      for (const [name, fn] of events) window.removeEventListener(name, fn, true);
      if (window[key] === created) delete window[key];
    }};
    window[key] = created;
    return created;
  }
}

})();
