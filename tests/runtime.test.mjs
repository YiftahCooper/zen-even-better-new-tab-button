// Executes the shipped module with a bounded browser API fixture. These tests
// verify lifecycle/input logic, not Gecko layout or Sine's implementation.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';
import test from 'node:test';

const source = readFileSync(new URL('../newtab-layout.uc.mjs', import.meta.url), 'utf8');
const ownerKey = '__evenBetterNewTabSlotSizing';
const sharedKey = '__zenSectionScrollRepair';
const sticky = '(-moz-pref("zen.tabs.vertical")) and (-moz-pref("btrnewtab.sticky")) and (-moz-pref("zen.tabs.show-newtab-vertical"))';
const query = sticky + ' and (-moz-pref("zen.view.show-newtab-button-top"))';

function fixture({ sine = true, startupPromise = Promise.resolve(), legacyStartup = false,
  buttonTop = 100, normalTop = 258, buttonHeight = 36, marginEnd = '2px', Services, essentials } = {}) {
  const styles = new Set(), listeners = new Map(), frames = new Map(), unloads = [];
  const prefs = new Map(['zen.tabs.vertical', 'btrnewtab.sticky', 'zen.tabs.show-newtab-vertical',
    'zen.view.show-newtab-button-top'].map(p => [p, true]));
  let frameId = 0;
  const window = {
    matchMedia(q) {
      if (q === sticky && essentials) return essentials.media;
      assert.equal(q, query);
      return { get matches() { return [...prefs.values()].every(Boolean); } };
    },
    addEventListener(name, fn) {
      if (!listeners.has(name)) listeners.set(name, new Set());
      listeners.get(name).add(fn);
    },
    removeEventListener(name, fn) { listeners.get(name)?.delete(fn); },
  };
  if (sine) window.addUnloadListener = fn => unloads.push(fn);
  if (legacyStartup) window.gZenWorkspaces = { promiseInitialized: startupPromise };
  else window.gZenStartup = { promiseInitialized: startupPromise };
  const frameAttribute = 'btrnewtab-rebuild-frame';
  const buttonAttributes = new Map(), layoutCalls = [];
  const button = {
    hasAttribute(name) { return buttonAttributes.has(name); },
    setAttribute(name, value) { buttonAttributes.set(name, value); layoutCalls.push(['set', name]); },
    removeAttribute(name) { buttonAttributes.delete(name); layoutCalls.push(['remove', name]); },
    getBoundingClientRect() {
      if (buttonAttributes.has(frameAttribute)) layoutCalls.push(['measure-hidden']);
      return { top: buttonTop, height: buttonAttributes.has(frameAttribute) ? 0 : buttonHeight };
    },
  };
  const normal = { getBoundingClientRect() { return { top: normalTop, height: 300 }; } };
  const document = {
    activeElement: null,
    getElementById(id) {
      if (id === 'tabbrowser-tabs') return essentials?.host;
      assert.equal(id, 'vertical-tabs-newtab-button'); return button;
    },
    querySelector(selector) {
      assert.equal(selector, '#tabbrowser-arrowscrollbox > zen-workspace[active="true"] .zen-workspace-normal-tabs-section');
      return normal;
    },
    createElementNS(ns, tag) {
      assert.equal(ns, 'http://www.w3.org/1999/xhtml');
      assert.equal(tag, 'style');
      const element = { remove() { styles.delete(element); } };
      return element;
    },
    documentElement: { appendChild(element) { styles.add(element); } },
  };
  const gBrowser = { selectedTab: null };
  const context = vm.createContext({ window, document, gBrowser, Services, console, setTimeout,
    ResizeObserver: essentials?.ResizeObserver,
    getComputedStyle(element) {
      assert.equal(element, button);
      return { position: 'absolute', positionAnchor: '--btrnewtab-active-normal', marginBlockEnd: marginEnd };
    },
    requestAnimationFrame(fn) { frames.set(++frameId, fn); return frameId; },
    cancelAnimationFrame(id) { frames.delete(id); },
  });
  return {
    window, document, styles, listeners, frames, prefs, gBrowser, unloads, button, layoutCalls,
    load() { vm.runInContext(source, context); },
    fire(type, extra = {}) {
      for (const fn of [...(listeners.get(type) ?? [])]) fn({ type, ...extra });
    },
    step(time = 16) {
      const pending = [...frames.values()]; frames.clear();
      for (const fn of pending) fn(time);
    },
    listenerCount() { return [...listeners.values()].reduce((n, set) => n + set.size, 0); },
  };
}

function tab({ active = true, height = 40 } = {}) {
  return {
    isConnected: true, calls: [],
    closest(selector) {
      assert.equal(selector, 'zen-workspace[active="true"] .zen-workspace-tabs-section');
      return active ? {} : null;
    },
    getBoundingClientRect() { return { height }; },
    scrollIntoView(options) { this.calls.push(JSON.parse(JSON.stringify(options))); },
  };
}

function dragTarget() {
  const pane = {
    isConnected: true, scrollHeight: 900, clientHeight: 300, scrollTop: 100,
    getBoundingClientRect() { return { left: 0, right: 200, top: 100, bottom: 400, height: 300 }; },
    contains(node) { return node === pane; },
  };
  const target = { closest(selector) {
    assert.equal(selector, 'zen-workspace[active="true"] .zen-workspace-pinned-tabs-section');
    return pane;
  } };
  return { pane, event: { target, clientX: 50, clientY: 395, dataTransfer: { types: ['application/x-moz-tabbrowser-tab'] } } };
}

test('load and repeated load leave one author style and one set of listeners', () => {
  const f = fixture(); f.load(); f.load();
  assert.equal(f.styles.size, 1);
  const style = [...f.styles][0];
  assert.equal(style.id, 'even-better-new-tab-slot-sizing');
  assert.ok(style.textContent.includes(`@media ${query}`));
  assert.match(style.textContent, /::part\(items-wrapper\) \{ min-height: 0 !important;/);
  assert.equal(f.window[sharedKey].owners.size, 1);
  assert.equal(f.listenerCount(), 9);
  // Sine can still hold a callback from an earlier generation.
  f.unloads[0]();
  assert.equal(f.styles.size, 1);
  f.unloads.at(-1)();
  assert.equal(f.styles.size, 0);
  assert.equal(f.listenerCount(), 0);
  assert.equal(f.window[sharedKey], undefined);
  assert.equal(f.window[ownerKey], undefined);
});

async function paintStartup(f) {
  await Promise.resolve(); f.step(); f.step();
}

test('overflowing Essentials follow selection above or below the tabs and release their measurements', async () => {
  const changes = new Set(), props = new Map(), observers = new Set();
  const media = {
    matches: true,
    addEventListener(name, fn) { assert.equal(name, 'change'); changes.add(fn); },
    removeEventListener(name, fn) { changes.delete(fn); },
    toggle(on) { this.matches = on; for (const fn of changes) fn(); },
  };
  const host = { style: {
    setProperty(name, value) { props.set(name, value); },
    removeProperty(name) { props.delete(name); },
  } };
  class ResizeObserver {
    constructor(fn) { this.fn = fn; }
    observe(el) { assert.equal(el, host); observers.add(this); }
    disconnect() { observers.delete(this); }
  }
  const f = fixture({ essentials: { host, ResizeObserver, media } });
  f.prefs.set('zen.view.show-newtab-button-top', false);
  const item = tab(), grid = { clientHeight: 130, scrollHeight: 300 };
  item.hasAttribute = name => name === 'zen-essential';
  item.closest = selector => selector.startsWith('.zen-essentials-container') ? grid : null;
  f.gBrowser.selectedTab = item;
  f.load(); await paintStartup(f); f.load(); await paintStartup(f);
  assert.equal(observers.size, 1); assert.equal(changes.size, 1);
  const resize = () => [...observers][0].fn([{ contentRect: { height: 350 } }]);
  resize(); f.step();
  assert.equal(props.get('--btrnewtab-list-height'), '350px');
  f.unloads[0]();
  assert.equal(props.get('--btrnewtab-list-height'), '350px', 'an old Sine callback cannot erase the current measurement');
  assert.deepEqual(item.calls, [{ block: 'nearest', inline: 'nearest', behavior: 'instant' }]);
  f.fire('TabSelect'); f.gBrowser.selectedTab = null; f.step();
  assert.equal(item.calls.length, 1, 'stale selection');
  f.gBrowser.selectedTab = item;
  grid.scrollHeight = 130; f.fire('TabSelect'); f.step();
  assert.equal(item.calls.length, 1, 'nothing to scroll');
  grid.scrollHeight = 300; f.fire('TabSelect'); media.toggle(false); f.step();
  assert.equal(item.calls.length, 1, 'hidden button');
  assert.equal(observers.size, 0); assert.equal(props.size, 0);
  media.toggle(true); resize(); f.step();
  assert.equal(item.calls.length, 2);
  f.prefs.set('zen.view.show-newtab-button-top', true);
  f.fire('TabSelect'); f.step(); assert.equal(item.calls.length, 3);
  f.fire('TabAddedToEssentials', { target: tab() }); f.step();
  assert.equal(item.calls.length, 3, 'a background move leaves the grid alone');
  f.fire('TabPinned', { target: item });
  f.fire('TabAddedToEssentials', { target: item }); f.step();
  assert.equal(item.calls.length, 4, 'pin and add for the same move reveal once');
  item.hasAttribute = () => false;
  for (const type of ['TabRemovedFromEssentials', 'TabPinned', 'TabUnpinned']) {
    f.fire(type, { target: item }); f.step();
  }
  assert.equal(item.calls.length, 7);
  item.style = { transform: 'translateY(-472px)' };
  f.fire('TabUnpinned', { target: item }); f.step(10); f.step(80);
  assert.equal(item.calls.length, 7, 'ignore the temporary position during a move');
  item.style.transform = ''; f.step(135);
  assert.equal(item.calls.length, 8, 'reveal the final position');
  assert.equal(item.calls.at(-1).behavior, 'smooth');
  f.window.gReduceMotion = true;
  item.style.transform = 'translateY(8px)';
  f.fire('TabPinned', { target: item }); f.step(180); f.step(500);
  assert.equal(f.frames.size, 0, 'a persistent transform cannot cause an endless loop');
  assert.equal(item.calls.length, 9);
  assert.equal(item.calls.at(-1).behavior, 'instant');
  item.hasAttribute = name => name === 'zen-glance-tab';
  f.fire('TabPinned', { target: item });
  item.hasAttribute = () => false; item.style.transform = ''; f.step(520);
  assert.equal(item.calls.length, 9, 'do not start a competing scroll while expanding a Glance');
  item.hasAttribute = name => name === 'zen-essential';
  f.fire('TabSelect'); f.unloads.at(-1)(); f.step();
  assert.equal(item.calls.length, 9);
  assert.equal(observers.size + props.size + changes.size + f.listenerCount(), 0);
});

test('startup repairs a stale button frame only after native restoration completes', async () => {
  const ready = Promise.withResolvers();
  const f = fixture({ startupPromise: ready.promise }); f.load();
  await paintStartup(f); assert.deepEqual(f.layoutCalls, []);
  ready.resolve(); await paintStartup(f);
  assert.deepEqual(f.layoutCalls, [
    ['set', 'btrnewtab-rebuild-frame'], ['measure-hidden'], ['remove', 'btrnewtab-rebuild-frame'],
  ]);
  assert.equal(f.button.hasAttribute('btrnewtab-rebuild-frame'), false);
});

test('startup leaves an already aligned button, including subpixel rounding, alone', async () => {
  for (const buttonTop of [220, 220.75]) {
    const f = fixture({ buttonTop }); f.load(); await paintStartup(f);
    assert.deepEqual(f.layoutCalls, []);
  }
});

test('startup recovery respects preference gates, hidden buttons and keyboard focus', async () => {
  for (const pref of ['zen.tabs.vertical', 'btrnewtab.sticky', 'zen.tabs.show-newtab-vertical', 'zen.view.show-newtab-button-top']) {
    const f = fixture(); f.prefs.set(pref, false); f.load(); await paintStartup(f);
    assert.deepEqual(f.layoutCalls, []);
  }
  const hidden = fixture({ buttonHeight: 0 }); hidden.load(); await paintStartup(hidden);
  assert.deepEqual(hidden.layoutCalls, []);
  const focused = fixture(); focused.document.activeElement = focused.button;
  focused.load(); await paintStartup(focused); assert.deepEqual(focused.layoutCalls, []);
});

test('unloading before native readiness or before the paint cancels startup recovery', async () => {
  const ready = Promise.withResolvers(); const early = fixture({ startupPromise: ready.promise });
  early.load(); early.unloads[0](); ready.resolve(); await paintStartup(early);
  assert.deepEqual(early.layoutCalls, []); assert.equal(early.frames.size, 0);
  const scheduled = fixture(); scheduled.load(); await Promise.resolve();
  scheduled.unloads[0](); scheduled.step(); scheduled.step();
  assert.deepEqual(scheduled.layoutCalls, []); assert.equal(scheduled.frames.size, 0);
});

test('older Zen startup waits on the workspace restoration promise', async () => {
  const ready = Promise.withResolvers();
  const f = fixture({ legacyStartup: true, startupPromise: ready.promise });
  f.load(); await paintStartup(f); assert.deepEqual(f.layoutCalls, []);
  ready.resolve(); await paintStartup(f);
  assert.equal(f.layoutCalls.filter(call => call[0] === 'measure-hidden').length, 1);
});

test('native window unload cleans up when no Sine unload API is present', () => {
  const f = fixture({ sine: false }); f.load(); f.fire('unload');
  assert.equal(f.styles.size, 0);
  assert.equal(f.listenerCount(), 0);
  assert.equal(f.window[sharedKey], undefined);
});

test('selection and focused folder reveal use nearest scrolling, not tab mutations', () => {
  const f = fixture(); f.load();
  const selected = tab(), focused = tab(); f.gBrowser.selectedTab = selected;
  f.fire('TabSelect'); f.step();
  assert.deepEqual(selected.calls, [{ block: 'nearest', inline: 'nearest', behavior: 'instant' }]);
  f.fire('focusin', { target: { closest(selector) {
    assert.equal(selector, 'tab, .tab-group-label-container'); return focused;
  } } }); f.step();
  assert.equal(focused.calls.length, 1);
  f.fire('resize'); f.step();
  assert.equal(selected.calls.length, 2);
});

test('accepting a New Tab address reveals a reused row even without TabSelect', () => {
  const f = fixture(); f.load();
  const selected = tab();
  f.gBrowser.selectedTab = selected;
  f.window.gZenUIManager = { _isOwner: id => id === 7 };
  const accept = { detail: { onElementPicked: true, closeSeq: 7 } };
  f.fire('ZenURLBarClosed', {detail: {onElementPicked: false, closeSeq: 7}});
  f.fire('ZenURLBarClosed', {detail: {onElementPicked: true, closeSeq: 6}});
  f.step();
  assert.equal(selected.calls.length, 0, 'cancellation and an old session leave the list alone');
  f.fire('ZenURLBarClosed', accept); f.step();
  assert.deepEqual(selected.calls, [{ block: 'nearest', inline: 'nearest', behavior: 'instant' }]);
  f.fire('TabSelect'); f.fire('ZenURLBarClosed', accept); f.step();
  assert.equal(selected.calls.length, 2, 'coalesces with a selection change');
  f.fire('ZenURLBarClosed', accept);
  f.gBrowser.selectedTab = tab();
  f.step();
  assert.equal(selected.calls.length, 2, 'never scroll back after the selection changes');
  f.unloads[0]();
  assert.equal(f.listenerCount(), 0);
});

test('closing a selected folder tab scrolls to its successor with motion only when allowed', () => {
  const f = fixture(); f.load();
  const selected = f.gBrowser.selectedTab = tab();
  selected.group = {localName: 'zen-folder'};
  const previousTab = tab();
  const select = () => f.fire('TabSelect', {detail: {previousTab}});
  select();
  previousTab.closing = true; // Zen sets this after TabSelect.
  f.step();
  f.window.gReduceMotion = true;
  select(); f.step();
  f.window.gReduceMotion = false;
  previousTab.closing = false;
  select(); f.step();
  selected.group = null;
  selected.pinned = previousTab.closing = true;
  select(); f.step();
  selected.pinned = false;
  select(); f.step();
  assert.deepEqual(selected.calls.map(c => c.behavior), ['smooth','instant','instant','smooth','instant']);
});

test('a folded selection waits for its native height animation and respects a later selection or unload', async () => {
  for (const outcome of ['finish', 'cancel', 'switch', 'unload', 'focus']) {
    const f = fixture(); f.load();
    const selected = f.gBrowser.selectedTab = tab();
    // A collapsed outer folder can hide the tab of an open inner folder.
    selected.group = {localName: 'zen-folder', collapsed: false};
    const motion = Promise.withResolvers();
    selected.getAnimations = () => [{effect: {getKeyframes: () => [{height: '0px'}]}, finished: motion.promise}];
    f.fire('TabSelect'); f.step();
    assert.equal(selected.calls.length, 0);
    if (outcome === 'focus') {
      const neighbor = tab();
      f.fire('focusin', {target: {closest: () => neighbor}}); f.step();
      assert.equal(neighbor.calls.length, 1);
    }
    if (outcome === 'switch') f.gBrowser.selectedTab = tab();
    if (outcome === 'unload') f.unloads[0]();
    if (outcome === 'cancel') motion.reject(new Error('replaced'));
    else motion.resolve();
    await new Promise(resolve => setImmediate(resolve));
    assert.deepEqual(selected.calls.map(c => c.behavior), outcome === 'finish' ? ['smooth'] : []);
  }
});

test('each controlling preference disables reveal and resumes without reload', () => {
  const f = fixture(); f.load(); const selected = tab(); f.gBrowser.selectedTab = selected;
  for (const pref of f.prefs.keys()) {
    f.prefs.set(pref, false); f.fire('TabSelect'); f.step();
    assert.equal(selected.calls.length, 0);
    f.prefs.set(pref, true);
  }
  f.fire('TabSelect'); f.prefs.set('btrnewtab.sticky', false); f.step();
  assert.equal(selected.calls.length, 0);
  f.prefs.set('btrnewtab.sticky', true); f.fire('TabSelect'); f.step();
  assert.equal(selected.calls.length, 1);
});

test('inactive, hidden, disconnected and superseded selections do not get revealed', () => {
  const f = fixture(); f.load();
  for (const selected of [tab({ active: false }), tab({ height: 0 }), Object.assign(tab(), { isConnected: false })]) {
    f.gBrowser.selectedTab = selected; f.fire('TabSelect'); f.step();
    assert.equal(selected.calls.length, 0);
  }
  const first = tab(), last = tab();
  f.gBrowser.selectedTab = first; f.fire('TabSelect');
  f.gBrowser.selectedTab = last; f.fire('TabSelect'); f.step();
  assert.equal(first.calls.length, 0); assert.equal(last.calls.length, 1);
});

test('pinned edge drag scrolls in both directions and stops away from edges', () => {
  const f = fixture(); f.load(); const { pane, event } = dragTarget();
  f.fire('dragover', event); f.step(); assert.ok(pane.scrollTop > 100);
  const lower = pane.scrollTop;
  f.fire('dragover', { ...event, clientY: 105 }); f.step(32);
  assert.ok(pane.scrollTop < lower);
  f.fire('dragover', { ...event, clientY: 250 });
  assert.equal(f.frames.size, 0);
});

test('invalid drags and disabled preferences cannot keep an autoscroll loop alive', () => {
  const f = fixture(); f.load(); const { pane, event } = dragTarget();
  for (const extra of [{ clientX: 250 }, { clientY: 99 }, { dataTransfer: { types: [] } }, { target: { closest: () => null } }]) {
    f.fire('dragover', event); f.fire('dragover', { ...event, ...extra });
    assert.equal(f.frames.size, 0);
  }
  pane.scrollHeight = 300; f.fire('dragover', event); assert.equal(f.frames.size, 0);
  pane.scrollHeight = 900; f.fire('dragover', event);
  f.prefs.set('btrnewtab.sticky', false); f.step();
  assert.equal(pane.scrollTop, 100); assert.equal(f.frames.size, 0);
});

test('drop, dragend, blur, leaving the pane and unload cancel outstanding frames', () => {
  for (const type of ['drop', 'dragend', 'blur', 'dragleave', 'unload']) {
    const f = fixture(); f.load(); const { pane, event } = dragTarget();
    f.fire('dragover', event);
    if (type === 'unload') f.unloads[0](); else f.fire(type, { relatedTarget: null });
    f.step(); assert.equal(pane.scrollTop, 100); assert.equal(f.frames.size, 0);
  }
  const f = fixture(); f.load(); f.gBrowser.selectedTab = tab();
  f.fire('TabSelect'); f.unloads[0](); f.step();
  assert.equal(f.gBrowser.selectedTab.calls.length, 0);
});

test('shared owner protocol keeps a peer alive in either unload order', () => {
  for (const newtabFirst of [true, false]) {
    const f = fixture(); f.load(); const shared = f.window[sharedKey];
    const peer = {}; shared.owners.set(peer, { matches: true });
    const selected = tab(); f.gBrowser.selectedTab = selected;
    if (newtabFirst) {
      f.unloads[0](); assert.equal(f.styles.size, 0);
      f.fire('TabSelect'); f.step(); assert.equal(selected.calls.length, 1);
      shared.release(peer);
    } else {
      shared.release(peer); f.fire('TabSelect'); f.step();
      assert.equal(selected.calls.length, 1); f.unloads[0]();
    }
    assert.equal(f.listenerCount(), 0); assert.equal(f.window[sharedKey], undefined);
  }
});

// Version 2: the ordinary list also scrolls while dragging at its edges, and a
// drag just above it (the New Tab row) scrolls it up, so tabs can move upwards.
function normalDrag(f, { scrollTop = 400 } = {}) {
  const normal = f.document.querySelector('#tabbrowser-arrowscrollbox > zen-workspace[active="true"] .zen-workspace-normal-tabs-section');
  Object.assign(normal, {
    isConnected: true, scrollHeight: 4000, clientHeight: 300, scrollTop,
    getBoundingClientRect() { return { left: 0, right: 200, top: 258, bottom: 558, height: 300 }; },
  });
  const inside = { closest(selector) {
    return selector.includes('normal-tabs-section') ? normal : null;
  } };
  const above = { closest: () => null };
  const event = y => ({ target: y < 258 ? above : inside, clientX: 50, clientY: y,
    dataTransfer: { types: ['application/x-moz-tabbrowser-tab'] } });
  return { normal, event };
}

test('ordinary list scrolls up at its top strip, faster nearer the edge, and down at its bottom', () => {
  const f = fixture(); f.load(); const { normal, event } = normalDrag(f);
  f.fire('dragover', event(300)); f.step();          // 6 px into a 48 px strip: slow
  const slow = 400 - normal.scrollTop;
  normal.scrollTop = 400;
  f.fire('dragover', event(259)); f.step(32);        // at the edge: fast
  const fast = 400 - normal.scrollTop;
  assert.ok(slow > 0 && fast > slow * 4, `slow ${slow}, fast ${fast}`);
  f.fire('dragover', event(400)); assert.equal(f.frames.size, 0);   // middle: no scroll
  normal.scrollTop = 400; f.fire('dragover', event(556)); f.step(48);
  assert.ok(normal.scrollTop > 400);
});

test('the New Tab row above the list scrolls it up at full speed and stops at the top', () => {
  const f = fixture(); f.load(); const { normal, event } = normalDrag(f, { scrollTop: 30 });
  f.fire('dragover', event(240)); f.step(); assert.ok(normal.scrollTop < 30);
  for (let t = 32; t < 200 && f.frames.size; t += 16) { normal.scrollTop = Math.max(0, normal.scrollTop); f.step(t); }
  normal.scrollTop = Math.max(0, normal.scrollTop); f.step(300);
  assert.equal(f.frames.size, 0);                     // nothing left to scroll
  f.fire('dragover', event(240)); assert.equal(f.frames.size, 0);
  f.fire('dragover', event(150)); assert.equal(f.frames.size, 0);  // far above: not the strip
});

test('a version 4 copy takes over an older shared copy and keeps both owners working', () => {
  const f = fixture();
  const oldListeners = [], oldOwners = new Map([[{}, { matches: true }]]);
  const old = { version: 3, owners: oldOwners, release(owner) {
    oldOwners.delete(owner);
    if (!oldOwners.size) { oldListeners.length = 0; if (f.window[sharedKey] === old) delete f.window[sharedKey]; }
  } };
  oldListeners.push('dragover');
  f.window[sharedKey] = old;
  const [oldOwner] = [...oldOwners.keys()];
  f.load();
  const shared = f.window[sharedKey];
  assert.notEqual(shared, old); assert.equal(shared.version, 4);
  assert.equal(oldListeners.length, 0);                // older listeners retired
  assert.equal(shared.owners.size, 2);
  old.release(oldOwner);                                // older mod unloads via its old handle
  assert.equal(shared.owners.size, 1); assert.equal(f.listenerCount(), 9);
  f.unloads[0]();
  assert.equal(f.listenerCount(), 0); assert.equal(f.window[sharedKey], undefined);
});

test('a second version 4 copy joins instead of replacing', () => {
  const f = fixture(); f.load(); const shared = f.window[sharedKey];
  const peer = {}; shared.owners.set(peer, { matches: true });
  f.load(); assert.equal(f.window[sharedKey], shared);
});

// A stand-in for Services.prefs: only user values, as Sine leaves them.
function userPrefs(values = {}) {
  const store = new Map(Object.entries(values));
  return {
    store,
    prefHasUserValue: name => store.has(name),
    getBoolPref: (name, fallback) => store.has(name) ? store.get(name) : fallback,
    getStringPref: (name, fallback) => store.has(name) ? store.get(name) : fallback,
    setStringPref: (name, value) => { store.set(name, value); },
    clearUserPref: name => { store.delete(name); },
  };
}

function migrated(values) {
  const prefs = userPrefs(values), f = fixture({ Services: { prefs } });
  f.load();
  for (const fn of f.unloads) fn();
  return Object.fromEntries(prefs.store);
}

// The dropdown defaults Sine writes when it builds the settings page, which can
// happen before the script's first run in 1.0.8.
const SINE_DEFAULTS = { 'btrtabs.corners': 'zen', 'btrfolders.corners': 'zen', 'btrnewtab.highlight': 'wide' };

test('1.0.8 migration moves old roundness and highlight choices to the dropdowns', () => {
  assert.deepEqual(migrated({}), {});
  // Untouched checkboxes (off by default): nothing to move; size boxes stay.
  assert.deepEqual(migrated({ 'btrtabs.border-radius': '8px' }), { 'btrtabs.border-radius': '8px' });
  // A size that matches a named choice becomes that choice; others become Custom.
  assert.deepEqual(migrated({ 'btrtabs.enable-border-radius': true, 'btrtabs.border-radius': ' 4px ',
    'btrfolders.enable-border-radius': true, 'btrfolders.border-radius': '18px' }),
  { 'btrtabs.border-radius': ' 4px ', 'btrtabs.corners': '4px',
    'btrfolders.border-radius': '18px', 'btrfolders.corners': 'custom' });
  assert.deepEqual(migrated({ 'btrtabs.enable-border-radius': true }), { 'btrtabs.corners': '8px' });
  assert.deepEqual(migrated({ 'btrfolders.enable-border-radius': true, 'btrfolders.border-radius': '0' }),
    { 'btrfolders.border-radius': '0', 'btrfolders.corners': '0px' });
  // A checkbox switched on and off again just goes.
  assert.deepEqual(migrated({ 'btrtabs.enable-border-radius': false, 'btrnewtab.zen-hover': false }), {});
});

test('1.0.7 New Tab Button choices become a width; the corners follow the tabs', () => {
  // 1.0.7, kept in view: zen-hover = the tabs' width; its own corners left the
  // width alone. Since 1.0.9 the corners always follow Tab Corners, so only the
  // width moves over, and no corner size is ever written.
  const cases = [
    [{ 'btrnewtab.zen-hover': true }, { 'btrnewtab.highlight': 'tabs' }],
    [{ 'btrnewtab.enable-border-radius': true, 'btrnewtab.border-radius': '12px' },
      { 'btrnewtab.border-radius': '12px' }],
    [{ 'btrnewtab.enable-border-radius': true, 'btrnewtab.zen-hover': true, 'btrnewtab.border-radius': '12px' },
      { 'btrnewtab.border-radius': '12px', 'btrnewtab.highlight': 'tabs' }],
    [{ 'btrnewtab.zen-hover': true, 'btrtabs.enable-border-radius': true, 'btrtabs.border-radius': '4px' },
      { 'btrtabs.border-radius': '4px', 'btrtabs.corners': '4px', 'btrnewtab.highlight': 'tabs' }],
    [{ 'btrnewtab.zen-hover': true, 'btrnewtab.border-radius': '23px' },
      { 'btrnewtab.border-radius': '23px', 'btrnewtab.highlight': 'tabs' }],
    [{ 'btrnewtab.enable-border-radius': false, 'btrnewtab.border-radius': '23px' }, { 'btrnewtab.border-radius': '23px' }],
    [{ 'btrnewtab.zen-hover': true, 'btrnewtab.enable-border-radius': false }, { 'btrnewtab.highlight': 'tabs' }],
    [{ 'btrnewtab.zen-hover': false, 'btrnewtab.enable-border-radius': true, 'btrnewtab.border-radius': '3px' },
      { 'btrnewtab.border-radius': '3px' }],
  ];
  for (const [before, after] of cases) {
    assert.deepEqual(migrated(before), after, JSON.stringify(before));
    // The same when Sine wrote its defaults first.
    const withDefaults = migrated({ ...SINE_DEFAULTS, ...before });
    assert.deepEqual(withDefaults, { ...SINE_DEFAULTS, ...after }, 'defaults first: ' + JSON.stringify(before));
  }
});

test('1.0.9 migration: the Custom Corners choices of 1.0.8 become their width', () => {
  const cases = [
    [{ 'btrnewtab.highlight': 'custom', 'btrnewtab.border-radius': '12px' }, { 'btrnewtab.highlight': 'wide', 'btrnewtab.border-radius': '12px' }],
    [{ 'btrnewtab.highlight': 'tabs-custom', 'btrnewtab.border-radius': '4px / 12px' },
      { 'btrnewtab.highlight': 'tabs', 'btrnewtab.border-radius': '4px / 12px' }],
    [{ 'btrnewtab.highlight': 'tabs', 'btrtabs.corners': '8px' }, { 'btrnewtab.highlight': 'tabs', 'btrtabs.corners': '8px' }],
    [{ 'btrnewtab.highlight': 'wide' }, { 'btrnewtab.highlight': 'wide' }],
    [{ ...SINE_DEFAULTS, 'btrnewtab.highlight': 'tabs-custom', 'btrnewtab.sticky': false },
      { ...SINE_DEFAULTS, 'btrnewtab.highlight': 'tabs', 'btrnewtab.sticky': false }],
  ];
  for (const [before, after] of cases) {
    assert.deepEqual(migrated(before), after, JSON.stringify(before));
    assert.deepEqual(migrated(migrated(before)), after, 'second run: ' + JSON.stringify(before));
  }
});

test('old choices win over defaults Sine wrote before the first run', () => {
  // The case from review: an 18px custom tab radius must not fall back to Zen's.
  assert.deepEqual(migrated({ ...SINE_DEFAULTS, 'btrtabs.enable-border-radius': true, 'btrtabs.border-radius': '18px' }),
    { ...SINE_DEFAULTS, 'btrtabs.corners': 'custom', 'btrtabs.border-radius': '18px' });
  assert.deepEqual(migrated({ ...SINE_DEFAULTS, 'btrfolders.enable-border-radius': true, 'btrfolders.border-radius': '8px' }),
    { ...SINE_DEFAULTS, 'btrfolders.corners': '8px', 'btrfolders.border-radius': '8px' });
  // Old checkboxes that were off leave the dropdowns as they are.
  assert.deepEqual(migrated({ ...SINE_DEFAULTS, 'btrtabs.enable-border-radius': false, 'btrnewtab.zen-hover': false }), SINE_DEFAULTS);
  // A dropdown holding something other than its default was set in 1.0.8 by the
  // user (Sine only ever writes the default), so it stays.
  // (1.0.8's "custom" then becomes its width, Wide.)
  assert.deepEqual(migrated({ 'btrtabs.enable-border-radius': true, 'btrtabs.corners': '999px',
    'btrnewtab.zen-hover': true, 'btrnewtab.highlight': 'custom' }),
  { 'btrtabs.corners': '999px', 'btrnewtab.highlight': 'wide' });
  assert.deepEqual(migrated({ 'btrnewtab.zen-hover': true, 'btrnewtab.highlight': 'tabs' }), { 'btrnewtab.highlight': 'tabs' });
});

test('migration runs once: a second run changes nothing', () => {
  for (const start of [
    { ...SINE_DEFAULTS, 'btrtabs.enable-border-radius': true, 'btrtabs.border-radius': '6px',
      'btrnewtab.enable-border-radius': true, 'btrnewtab.zen-hover': true },
    { 'btrnewtab.zen-hover': true, 'btrfolders.enable-border-radius': true },
  ]) {
    const prefs = userPrefs(start);
    const f = fixture({ Services: { prefs } }); f.load();
    const first = Object.fromEntries(prefs.store);
    assert.ok(!Object.keys(first).some(k => /enable-border-radius|zen-hover/.test(k)), 'old checkboxes cleared');
    f.load();                                           // a second window or a Sine reload
    assert.deepEqual(Object.fromEntries(prefs.store), first);
    prefs.store.set('btrtabs.corners', 'zen');          // the user then picks Zen's Default
    prefs.store.set('btrnewtab.highlight', 'wide');
    f.load();
    assert.equal(prefs.store.get('btrtabs.corners'), 'zen');
    assert.equal(prefs.store.get('btrnewtab.highlight'), 'wide');
  }
});

test('migration never writes a corner size, so an immediate double load loses nothing', async () => {
  // Sine builds its size variables from the size boxes before mod scripts run.
  // The migration leaves every size box as it was, so those variables stay
  // right without a refresh, however often and however fast the script loads.
  for (const start of [
    { 'btrnewtab.zen-hover': true, 'btrtabs.enable-border-radius': true, 'btrtabs.border-radius': '4px' },
    { ...SINE_DEFAULTS, 'btrnewtab.zen-hover': true, 'btrnewtab.enable-border-radius': true, 'btrnewtab.border-radius': '23px' },
    { 'btrnewtab.zen-hover': true, 'btrnewtab.border-radius': '23px', 'btrfolders.enable-border-radius': true },
  ]) {
    const prefs = userPrefs(start), calls = [];
    const f = fixture({ Services: { prefs } });
    f.window.SineAPI = { manager: { rebuildMods: (...a) => { calls.push(a); return Promise.resolve(); } } };
    f.load(); f.load();                               // a Sine reload right after startup
    await new Promise(r => setTimeout(r, 20));
    const sizes = o => Object.fromEntries(Object.entries(o).filter(([k]) => k.endsWith('.border-radius')));
    assert.deepEqual(sizes(Object.fromEntries(prefs.store)), sizes(start), JSON.stringify(start));
    assert.deepEqual(Object.fromEntries(prefs.store), migrated(start), 'same as one load');
    assert.deepEqual(calls, [], 'no refresh needed');
    assert.equal(f.styles.size, 1);
    for (const fn of f.unloads) fn();
  }
});

// A Sine settings page as Sine builds it: each dropdown is a row whose id is the
// preference name with dashes, holding a menulist with one menuitem per choice.
function settingsPage(shown) {
  const OPTIONS = { 'btrnewtab-highlight': { wide: 'Wide (Default)', tabs: 'As Wide as Tabs' },
    'btrtabs-corners': { zen: "Zen's Default", '4px': 'Slightly Rounded (4 px)', custom: 'Custom Size' },
    'btrfolders-corners': { zen: "Zen's Default", '4px': 'Slightly Rounded (4 px)', custom: 'Custom Size' } };
  const element = attrs => ({ attrs, getAttribute: n => attrs[n], setAttribute: (n, v) => { attrs[n] = String(v); } });
  const rows = Object.fromEntries(Object.entries(OPTIONS).map(([id, options]) => {
    const items = Object.entries(options).map(([value, label]) => element({ value, label }));
    const list = element({ value: shown[id], label: options[shown[id]] });
    list.querySelectorAll = () => items;
    // Attached menus keep the item they picked until selectedItem is set.
    list.selectedItem = items.find(i => i.attrs.value === shown[id]);
    return [id, { querySelector: () => list, list }];
  }));
  return { document: { getElementById: id => rows[id] ?? null },
    shown: () => Object.fromEntries(Object.entries(rows).map(([id, r]) => [id, [r.list.attrs.value, r.list.attrs.label, r.list.selectedItem?.attrs.value]])) };
}

test('an open Sine settings page shows the migrated choices, also after an immediate double load', () => {
  const page = settingsPage({ 'btrnewtab-highlight': 'wide', 'btrtabs-corners': 'zen', 'btrfolders-corners': 'zen' });
  const prefs = userPrefs({ ...SINE_DEFAULTS, 'btrnewtab.zen-hover': true, 'btrnewtab.enable-border-radius': true,
    'btrtabs.enable-border-radius': true, 'btrtabs.border-radius': '4px' });
  const browserWindow = { document: { getElementById: () => null }, gBrowser: { browsers: [{ contentDocument: page.document }, { get contentDocument() { throw new Error('remote'); } }] } };
  const f = fixture({ Services: { prefs, wm: { getEnumerator: () => [browserWindow] } } });
  f.load(); f.load();
  assert.deepEqual(page.shown(), { 'btrnewtab-highlight': ['tabs', 'As Wide as Tabs', 'tabs'],
    'btrtabs-corners': ['4px', 'Slightly Rounded (4 px)', '4px'], 'btrfolders-corners': ['zen', "Zen's Default", 'zen'] });
  // Nothing to move: the page is left alone.
  const quiet = settingsPage({ 'btrnewtab-highlight': 'tabs', 'btrtabs-corners': 'zen', 'btrfolders-corners': 'zen' });
  const g = fixture({ Services: { prefs: userPrefs({ 'btrnewtab.highlight': 'tabs' }), wm: { getEnumerator: () => [{ document: quiet.document }] } } });
  g.load();
  assert.deepEqual(quiet.shown()['btrnewtab-highlight'], ['tabs', 'As Wide as Tabs', 'tabs']);
  for (const fn of [...f.unloads, ...g.unloads]) fn();
});

test('a failing preference service does not stop the layout helper', () => {
  const prefs = { prefHasUserValue() { throw new Error('boom'); } };
  const errors = [], realError = console.error;
  console.error = e => errors.push(e);
  try {
    const f = fixture({ Services: { prefs } }); f.load();
    assert.equal(f.styles.size, 1);
    assert.equal(errors.length, 1);
  } finally { console.error = realError; }
});
