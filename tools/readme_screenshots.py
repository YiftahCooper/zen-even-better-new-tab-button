"""Capture the pictures used in README.md.

Runs a disposable Zen with only this mod on a private, invisible Xvfb screen, using
zenshot.py and zenprobe.py from the Zen-Mods repository (development/tools/).
Builds a neutral sidebar from a local test server and writes the pictures to
assets/. Never touches any other Zen profile.

Needs Python with numpy and Pillow (Pillow encodes the GIF). For example:

    cd <this repo>/.backup-scratch && uv venv venv && VIRTUAL_ENV=$PWD/venv uv pip install pillow numpy

Run (WSL), with the Zen-Mods test tools of December 2026 or later (they find the
Linux Zen build and Xvfb in Zen-Mods' .backup-scratch/, and Windows' Segoe UI font
if it was copied there):

    ZENSHOT_TOOLS=<Zen-Mods>/development/tools \
        .backup-scratch/venv/bin/python tools/readme_screenshots.py [shot ...] [--full]

With no shot names it captures all of them, in order. Some names are checks.
"bottom" checks that the last row and the bottom + are separate and clickable.
"press" holds a mouse button near each end of the + until the animation
finishes and checks that releasing it opens the New Tab prompt.
"folder-edges" checks the first and last icons in fully rounded nested folders.
"short-sidebar" checks 12 Essentials, a tall folder, tab widths and the button
in a short window. Run it on its own as it changes the disposable layout.
"corners" sets every Tab Corners, Folder Corners and New Tab Button Highlight
choice and prints PASS or FAIL against the real sidebar, "preview" compares
the settings preview with the real sidebar, and "migration" (run on its own) starts
Zen with 1.0.7 settings plus the defaults Sine writes, and checks they moved to the
dropdowns; "migration-108" (also on its own) does the same for a 1.0.8 Custom Corners choice. tools/upgrade_check.py compared 1.0.7 and 1.0.8 for many old combinations;
tools/highlight_compare.py photographs the + highlight in 1.0.8 and in this checkout. --full also saves each
uncropped screen to .backup-scratch/shots/ for checking crops. ZENSHOT_DISPLAY picks
the private screen (default 127.0.0.1:95). Pictures are drawn at double resolution
(scale 2), so crops are given in CSS pixels and saved twice as large.

The press in the GIF uses a WebDriver mouse, which sets the real :hover and
:active states. The pointer leaves the button before the release, so no tab opens.
"""
import base64, http.server, json, os, shutil, socketserver, struct, sys, threading, time, zlib
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TOOLS = Path(os.environ.get('ZENSHOT_TOOLS', REPO.parent / 'Zen-Mods' / 'development' / 'tools'))
sys.path.insert(0, str(TOOLS))
import zenprobe  # noqa: E402
from zenshot import Screen, _png  # noqa: E402

OUT = REPO / 'assets'
SCRATCH = REPO / '.backup-scratch' / 'shots'

# zenprobe stages only the files theme.json names. Sine itself also finds
# preferences.json in the repository and records it, so do the same here.
_install = zenprobe.install_mods


def install_mods(target, mods):
    _install(target, mods)
    data = json.loads((target / 'mods.json').read_text())
    for folder in mods:
        mod_id = json.loads((Path(folder) / 'theme.json').read_text())['id']
        shutil.copy(Path(folder) / 'preferences.json', target / mod_id / 'preferences.json')
        data[mod_id]['preferences'] = 'preferences.json'
    (target / 'mods.json').write_text(json.dumps(data))


zenprobe.install_mods = install_mods

TITLES = ['Project notes', 'Weekly plan', 'Quarterly report', 'Draft letter', 'Design specs',
          'Budget sheet', 'Recipes', 'Travel ideas', 'Reading list', 'Music', 'Morning news',
          'Photo album', 'Calendar', 'Garden plan', 'Book club', 'Workout log', 'Shopping list',
          'Meeting agenda', 'Team wiki', 'Bike repair', 'Language lessons', 'Weather',
          'Train times', 'Film night', 'Podcast notes', 'Home budget', 'Birthday ideas',
          'Museum visit', 'Coffee guide', 'Holiday photos', 'Concert tickets', 'Bird guide',
          'Map of the park', 'Bread recipe', 'Night sky', 'Chess puzzles', 'Paint colours',
          'Hiking routes', 'Tea notes', 'Old letters', 'Pottery class', 'Sketchbook',
          'Bus routes', 'Plant care', 'Board games']
COLOURS = ['#5f95eb', '#51c67c', '#e3bd41', '#e76565', '#9b79ea', '#ef8f4b', '#e46da9', '#3ebcd2']


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        key = self.path.strip('/').split('?')[0]
        if not key.isdigit():
            self.send_response(404)
            self.end_headers()
            return
        n = int(key)
        title, colour = TITLES[n % len(TITLES)], COLOURS[n % len(COLOURS)]
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">'
               f'<rect width="16" height="16" rx="4" fill="{colour}"/></svg>')
        icon = 'data:image/svg+xml;base64,' + base64.b64encode(svg.encode()).decode()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(f'<!doctype html><title>{title}</title><link rel="icon" href="{icon}">'
                         f'<body style="font:16px sans-serif;margin:40px;color:#333;background:#fafafa">'
                         f'<h1>{title}</h1><p>An example page.</p></body>'.encode())


PREFS = {
    # Light chrome and pages.
    'ui.systemUsesDarkTheme': 0, 'layout.css.prefers-color-scheme.content-override': 1,
    'browser.theme.content-theme': 1, 'browser.theme.toolbar-theme': 1,
    'sine.is-cosine': False,
    'zen.developer-mode.show-callout': False,  # keep the welcome panel out of the sidebar
    'browser.chrome.toolbar_tips': False,  # no tooltip over the hovered + button
    'ui.click_hold_context_menus.delay': 30000,  # holding + must not open the container menu
    'zen.view.sidebar-expanded': True,
    'zen.tabs.show-newtab-vertical': True, 'zen.view.show-newtab-button-top': True,
    # The mod's own defaults (Sine writes them when its settings page first lists the mod).
    'btrnewtab.sticky': True, 'btrnewtab.plusanim': True,
}

LIB = r'''
const SP = Services.scriptSecurityManager.getSystemPrincipal();
const sleep = ms => new Promise(r => setTimeout(r, ms));
const until = async (fn, ms = 8000) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { if (fn()) return true; await sleep(30); } return false; };
const T = window.__ntbShots = {
  sleep, until, SP,
  async tab(n) {
    const url = T.base + '/' + n;
    const t = gBrowser.addTab(url, {triggeringPrincipal: SP, inBackground: true});
    await until(() => !t.hasAttribute('busy') && t.linkedBrowser.currentURI.spec === url && t.label !== url);
    return t;
  },
  rect(el) { const r = el.getBoundingClientRect(); return {x: r.left, y: r.top, w: r.width, h: r.height}; },
  normal: () => document.querySelector('#tabbrowser-arrowscrollbox > zen-workspace[active="true"] .zen-workspace-normal-tabs-section'),
  pinned: () => document.querySelector('zen-workspace[active="true"] .zen-workspace-pinned-tabs-section'),
  button: () => document.getElementById('vertical-tabs-newtab-button'),
  sidebar: () => T.rect(document.getElementById('navigator-toolbox')),
  async rebuild() { await SineAPI.manager.rebuildMods(false, false); await sleep(800); },
};
return true;
'''
WRAP = ('const args = arguments; return (async (arguments) => { const T = window.__ntbShots;'
        ' const {sleep, until, SP} = T; %s })(args);')

SETUP = r'''
  document.querySelectorAll('zen-sidebar-notification').forEach(n => n.remove());
  gNavToolbox.style.width = '280px';
  const first = gBrowser.tabs[0];
  const tabs = [];
  // Zen puts each new tab at the top of the list, so open them last to first.
  for (let i = 43; i >= 0; i--) tabs.unshift(await T.tab(i));
  for (const t of tabs.slice(0, 3)) gBrowser.pinTab(t);
  gBrowser.selectedTab = tabs[3];
  if (first && !tabs.includes(first)) gBrowser.removeTab(first);
  T.tabs = tabs;
  await sleep(1000);
  return true;
'''


def grab(s, name, crop, full=False):
    if full:
        s.grab(SCRATCH / f'{Path(name).stem}-full.png')
    w, h = s.grab(OUT / name, crop=crop)
    print(f'{name} {w}x{h}', flush=True)
    return w, h


def sidebar_crop(js):
    """The sidebar from the Space name down to the bottom buttons, so the address
    field (which shows the local test address) stays out of the picture."""
    r = js('''const s = T.sidebar(), ws = document.querySelector('zen-workspace[active="true"] .zen-current-workspace-indicator');
              const n = T.normal().getBoundingClientRect();
              return {x: s.x, w: s.w, top: ws ? ws.getBoundingClientRect().top : 84, bottom: n.bottom};''')
    return (r['x'], r['top'] - 1, r['w'], r['bottom'] - r['top'] + 6)


def probe(s, js, full):
    s.grab(SCRATCH / 'probe-full.png')
    print(js('''return {sidebar: T.sidebar(), button: T.rect(T.button()), normal: T.rect(T.normal()),
                pinned: T.rect(T.pinned()), tabs: gBrowser.tabs.length,
                pos: getComputedStyle(T.button()).position};'''), flush=True)


ZEN = []


def pointer(steps):
    """A real WebDriver mouse in the browser window (sets :hover and :active)."""
    ZEN[0].m.command('Marionette:SetContext', {'value': 'chrome'})
    ZEN[0].m.command('WebDriver:PerformActions', {'actions': [
        {'type': 'pointer', 'id': 'mouse', 'parameters': {'pointerType': 'mouse'}, 'actions': steps}]})


def bottom(s, js, full):
    """A stable button and a successful hit on it do not rule out a tab underneath."""
    try:
        for expanded in (True, False):
            result = js("""
                Services.prefs.setBoolPref('zen.view.show-newtab-button-top', false);
                Services.prefs.setBoolPref('zen.view.sidebar-expanded', arguments[0]);
                await sleep(1100);
                const tab = [...T.normal().querySelectorAll('tab')].filter(t => t.clientHeight).at(-1);
                tab.scrollIntoView({block:'end',behavior:'instant'});
                await sleep(400);
                const button = T.button(), t = T.rect(tab), b = T.rect(button);
                const hit = r => document.elementFromPoint(r.x + r.w / 2, r.y + r.h / 2);
                return {gap:b.y - (t.y + t.h), widthDelta:T.rect(T.normal()).w - T.sidebar().w,
                        tabHit:tab.contains(hit(t)), buttonHit:button.contains(hit(b))};
            """, expanded)
            if full:
                s.grab(SCRATCH / f'bottom-{expanded}.png')
            if (result['gap'] < -1 or abs(result['widthDelta']) > 1
                    or not result['tabHit'] or not result['buttonHit']):
                raise AssertionError(f'Bottom +, expanded={expanded}: {result}')
            print(f'PASS bottom +, expanded={expanded}', result, flush=True)
    finally:
        js("""Services.prefs.setBoolPref('zen.view.sidebar-expanded', true);
              Services.prefs.setBoolPref('zen.view.show-newtab-button-top', true);
              await sleep(1100); return true;""")


def paste_preview(js):
    """Use the disposable screen's clipboard, then return to a normal click."""
    b = js("""
        Cc['@mozilla.org/widget/clipboardhelper;1'].getService(Ci.nsIClipboardHelper)
            .copyString(T.base + '/paste');
        T.pressButton().scrollIntoView({block:'nearest', behavior:'instant'});
        await sleep(250);
        return T.rect(T.pressButton());
    """)
    pointer([{'type': 'pointerMove', 'x': round(b['x'] + b['w'] / 2),
              'y': round(b['y'] + b['h'] / 2), 'duration': 0}])

    def ctrl(action):
        ZEN[0].m.command('WebDriver:PerformActions', {'actions': [
            {'type': 'key', 'id': 'keyboard', 'actions': [{'type': action, 'value': '\ue009'}]}]})

    ctrl('keyDown')
    try:
        if not js("""
            return until(() => {
                const b = T.pressButton();
                if (!b.hasAttribute('zen-paste-and-search')) return false;
                const icon = T.rect(b.querySelector('.toolbarbutton-icon'));
                const label = T.rect(b.querySelector('.toolbarbutton-text'));
                const preview = T.rect(b.querySelector('.zen-tab-sublabel'));
                return label.w > 0 && preview.w > 0 && icon.x + icon.w <= Math.min(label.x, preview.x);
            }, 1800);
        """):
            raise AssertionError('Expected Paste & Search and a preview beside the icon')
    finally:
        ctrl('keyUp')
    if not js("return until(() => !T.pressButton().hasAttribute('zen-paste-and-search'), 1500);"):
        raise AssertionError('The scrolling + did not return after Ctrl was released')
    print('PASS scrolling Paste & Search and release', flush=True)


def press(s, js, full):
    """Exercise the whole press, including a stationary release near each edge."""
    try:
        for sticky in (True, False):
            for top in (True, False):
                js("""
                    Services.prefs.setBoolPref('btrnewtab.sticky', arguments[0]);
                    Services.prefs.setBoolPref('zen.view.show-newtab-button-top', arguments[1]);
                    T.pressButton = () => arguments[0] ? T.button() :
                        [...document.querySelectorAll('#tabs-newtab-button')].find(b => b.clientWidth);
                    await sleep(700);
                """, sticky, top)
                if not sticky and top:
                    paste_preview(js)
                for side in ('left', 'right'):
                    b = js("""
                        const button = T.pressButton();
                        button.scrollIntoView({block:'nearest', behavior:'instant'});
                        await sleep(250);
                        return T.rect(button);
                    """)
                    x = round(b['x'] + (2 if side == 'left' else b['w'] - 2))
                    y = round(b['y'] + b['h'] / 2)
                    name = f'press-sticky-{sticky}-top-{top}-{side}'
                    pointer([{'type': 'pointerMove', 'x': x, 'y': y, 'duration': 0},
                             {'type': 'pointerDown', 'button': 0}])
                    try:
                        result = js("""
                            await sleep(300);
                            const b = T.pressButton(), bg = getComputedStyle(b, '::after');
                            return {active: b.matches(':active'), hit: b.contains(document.elementFromPoint(...arguments)),
                                    scale: bg.scale, radius: bg.borderRadius === getComputedStyle(b).borderRadius,
                                    shape: bg.cornerShape === getComputedStyle(b).cornerShape};
                        """, x, y)
                        if full:
                            s.grab(SCRATCH / f'{name}.png')
                    finally:
                        pointer([{'type': 'pointerUp', 'button': 0}])
                    opened = js("return until(() => gURLBar.focused && gURLBar.hasAttribute('zen-newtab'), 1500);")
                    if not (opened and result['active'] and result['hit'] and result['scale'] == '0.95'
                            and result['radius'] and result['shape']):
                        raise AssertionError(f'{name} opened={opened}, {result}')
                    print('PASS', name, result, flush=True)
                    # The prompt reports focus before Zen finishes opening it.
                    js("await sleep(350);")
                    ZEN[0].m.command('WebDriver:PerformActions', {'actions': [
                        {'type': 'key', 'id': 'keyboard', 'actions': [
                            {'type': action, 'value': '\ue00c'} for action in ('keyDown', 'keyUp')]}]})
                    if not js("return until(() => !gURLBar.hasAttribute('zen-newtab'), 1500);"):
                        raise AssertionError(f'{name} failed to dismiss the New Tab prompt')
                    js("await sleep(400);")
    finally:
        js("""Services.prefs.setBoolPref('btrnewtab.sticky', true);
              Services.prefs.setBoolPref('zen.view.show-newtab-button-top', true);
              await sleep(700);""")


def sticky_demo(s, js, full):
    """The ordinary list scrolls under the fixed + button; then a press on the button."""
    js('gBrowser.selectedTab = T.tabs[3]; await sleep(300); T.normal().scrollTop = 0; await sleep(600); return 1;')
    crop = sidebar_crop(js)
    frames = []

    def frame(ms):
        path = SCRATCH / f'gif-{len(frames):02d}.png'
        s.grab(path, crop=crop)
        frames.append((path, ms))

    if full:
        s.grab(SCRATCH / 'sticky-demo-full.png')
    frame(1200)
    top = js('const n = T.normal(); return n.scrollHeight - n.clientHeight;')
    steps = 10
    for i in range(1, steps + 1):
        js('T.normal().scrollTop = arguments[0]; await sleep(150); return 1;', top * i / steps)
        frame(1000 if i == steps else 160)
    for i in range(steps - 2, -1, -2):
        js('T.normal().scrollTop = arguments[0]; await sleep(150); return 1;', top * i / steps)
        frame(160)
    frame(700)
    # Hover, press and hold, then leave before releasing (so no tab opens).
    b = js('const r = T.button().getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2];')
    pointer([{'type': 'pointerMove', 'x': int(b[0]), 'y': int(b[1]), 'duration': 0}])
    js('await sleep(500); return 1;')
    frame(700)
    pointer([{'type': 'pointerDown', 'button': 0}])
    js('await sleep(300); return 1;')
    print('press', js('''const i = T.button().querySelector(".toolbarbutton-icon");
        return [T.button().matches(":active"), getComputedStyle(T.button(), "::after").scale, getComputedStyle(i).transform];'''), flush=True)
    frame(1200)
    pointer([{'type': 'pointerMove', 'x': 700, 'y': 400, 'duration': 0}, {'type': 'pointerUp', 'button': 0}])
    js('await sleep(600); return 1;')
    frame(1400)
    print('after press: tabs', js('return gBrowser.tabs.length;'), 'open popups',
          js('return [...document.querySelectorAll("menupopup, panel")].filter(p => p.state === "open").map(p => p.id);'), flush=True)
    from PIL import Image
    images = [Image.open(p).convert('RGB') for p, _ in frames]
    pal = images[0].quantize(colors=64, method=Image.Quantize.MEDIANCUT)
    q = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in images]
    q[0].save(OUT / 'sticky-demo.gif', save_all=True, append_images=q[1:],
              duration=[ms for _, ms in frames], loop=0, optimize=True, disposal=1)
    print('sticky-demo.gif', images[0].size, len(frames), 'frames',
          (OUT / 'sticky-demo.gif').stat().st_size, 'bytes', flush=True)


def collapsed_sidebar(s, js, full):
    js('''Services.prefs.setBoolPref('zen.view.sidebar-expanded', false); await sleep(1500);
          const n = T.normal(); n.scrollTop = (n.scrollHeight - n.clientHeight) / 2; await sleep(500); return 1;''')
    r = js('''const s = T.sidebar(), p = T.pinned().getBoundingClientRect(), n = T.normal().getBoundingClientRect();
              return {x: s.x, w: s.w, top: p.top, bottom: n.bottom};''')
    grab(s, 'collapsed-sidebar.png', (r['x'], r['top'] - 6, r['w'], min(r['bottom'], r['top'] + 470) - r['top'] + 6), full)
    js("Services.prefs.setBoolPref('zen.view.sidebar-expanded', true); await sleep(1500); T.normal().scrollTop = 0; return 1;")


FOLDER = r'''
  if (!T.folder) {
    T.folder = gZenFolders.createFolder(T.tabs.slice(4, 19), {label: 'Reading', renameFolder: false});
    await sleep(1200);
  }
  T.folder.collapsed = arguments[0]; await sleep(1200);
  return 1;
'''


def folder_edges(s, js, full):
    """A large radius on the list itself can cut off rows at both ends."""
    js(FOLDER, False)
    js("""
        for (const key of ['btrtabs.corners', 'btrfolders.corners'])
            Services.prefs.setStringPref(key, '999px');
        T.nested = gZenFolders.createFolder(T.tabs.slice(21, 35),
            {label: 'News', renameFolder: false, insertAfter: T.tabs[9]});
        await sleep(850);
        if (!T.folder.contains(T.nested)) throw new Error('Expected a nested folder');
    """)
    failures = []
    try:
        for group in ('folder', 'nested'):
            for edge in ('first', 'last'):
                result = js("""
                    const folder = T[arguments[0]];
                    const rows = [...folder.groupContainer.children].filter(t => t.localName === 'tab' && t.clientHeight);
                    const tab = rows.at(arguments[1] === 'first' ? 0 : -1);
                    tab.scrollIntoView({block: 'center', behavior: 'instant'});
                    await sleep(300);
                    const icon = T.rect(tab.querySelector('.tab-icon-stack'));
                    const hit = document.elementFromPoint(icon.x + icon.w / 2, icon.y + icon.h / 2);
                    return {label: tab.label, hit: !!icon.w && tab.contains(hit),
                            radius: getComputedStyle(tab.querySelector('.tab-background')).borderRadius};
                """, group, edge)
                if full:
                    s.grab(SCRATCH / f'{group}-{edge}.png')
                ok = result['hit'] and result['radius'] == '999px'
                print('PASS' if ok else 'FAIL', group, edge, result, flush=True)
                if not ok:
                    failures.append((group, edge, result))
        if failures:
            raise AssertionError(f'Rounded folder rows: {failures}')
    finally:
        js("""for (const key of ['btrtabs.corners', 'btrfolders.corners'])
                  Services.prefs.clearUserPref(key);""")


def tall_pinned(s, js, full):
    js(FOLDER, False)
    js('''const p = T.pinned(); p.scrollTop = (p.scrollHeight - p.clientHeight) * 0.45;
          gBrowser.selectedTab = T.tabs[20]; await sleep(300); T.normal().scrollTop = 0; await sleep(500); return 1;''')
    print(js('''const n = T.normal(), p = T.pinned();
                return {pinned: [p.clientHeight, p.scrollHeight], normal: [n.clientHeight, n.scrollHeight], button: T.rect(T.button())};'''), flush=True)
    grab(s, 'tall-pinned.png', sidebar_crop(js), full)


RADII = '''const tab = gBrowser.selectedTab.querySelector('.tab-background');
  return [getComputedStyle(T.button()).borderRadius, getComputedStyle(tab).borderRadius];'''


def roundness(s, js, full):
    """Two crops side by side: Tab Corners "Square", then "Fully Rounded": the
    + button's highlight follows the tabs. The pointer rests on the + button so its
    highlight shows."""
    js(FOLDER, True)
    js('gBrowser.selectedTab = T.tabs[3]; await sleep(300); T.pinned().scrollTop = 0; T.normal().scrollTop = 0; await sleep(500); return 1;')
    r = js('''const p = T.pinned().getBoundingClientRect(), n = T.normal().getBoundingClientRect();
              const b = T.button().getBoundingClientRect();
              return {top: p.top, bottom: n.top + 2 * 40 + 4, button: [b.left + b.width / 2, b.top + b.height / 2]};''')
    crop = (0, r['top'] - 6, 280, r['bottom'] - r['top'] + 6)
    pointer([{'type': 'pointerMove', 'x': int(r['button'][0]), 'y': int(r['button'][1]), 'duration': 0}])
    js('await sleep(600); return 1;')
    a, b = SCRATCH / 'round-off.png', SCRATCH / 'round-on.png'
    js("Services.prefs.setStringPref('btrtabs.corners', '0px'); await sleep(800); return 1;")
    print('square', js(RADII), flush=True)
    s.grab(a, crop=crop)
    js("Services.prefs.setStringPref('btrtabs.corners', '999px'); await sleep(800); return 1;")
    print('fully rounded', js(RADII), flush=True)
    s.grab(b, crop=crop)
    pointer([{'type': 'pointerMove', 'x': 700, 'y': 400, 'duration': 0}])
    if full:
        s.grab(SCRATCH / 'roundness-full.png')
    js("Services.prefs.clearUserPref('btrtabs.corners'); await sleep(500); return 1;")
    side_by_side(a, b, OUT / 'roundness.png')


# Every corner and highlight choice, measured on the real sidebar. Prints PASS or
# FAIL per choice. Zen's own corners are read first, with every choice at its default.
CORNERS = r'''
  const P = Services.prefs, out = [];
  const tabBg = () => T.tabs[3].querySelector('.tab-background');
  const folder = () => document.querySelector('zen-folder > .tab-group-label-container');
  const radius = (el, pseudo) => getComputedStyle(el, pseudo).borderTopLeftRadius;
  const box = el => { const r = el.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right)]; };
  // Zen has a #tabs-newtab-button per workspace; only the active one is laid out.
  const button = () => P.getBoolPref('btrnewtab.sticky') ? T.button()
    : [...document.querySelectorAll('#tabs-newtab-button')].find(b => b.getBoundingClientRect().width);
  const settle = () => sleep(250);
  for (const k of ['btrtabs.corners', 'btrfolders.corners', 'btrnewtab.highlight']) P.clearUserPref(k);
  await settle();
  const zen = {tab: radius(tabBg()), folder: radius(folder(), '::before'), wide: radius(button()), wideBox: box(button())};
  out.push(['Zen defaults', zen]);
  P.setStringPref('btrtabs.border-radius', '6px'); P.setStringPref('btrfolders.border-radius', '10px');
  await T.rebuild();
  const want = {zen: null, '0px': '0px', '4px': '4px', '8px': '8px', '999px': '999px'};
  for (const [kind, get, own] of [['btrtabs', () => radius(tabBg()), '6px'], ['btrfolders', () => radius(folder(), '::before'), '10px']]) {
    for (const value of ['zen', '0px', '4px', '8px', '999px', 'custom']) {
      P.setStringPref(kind + '.corners', value); await settle();
      const expect = value === 'zen' ? (kind === 'btrtabs' ? zen.tab : zen.folder) : value === 'custom' ? own : want[value];
      out.push([kind + '.corners=' + value, get() === expect, get(), expect]);
    }
    P.setStringPref(kind + '.corners', 'zen');
  }
  // Essentials keep Zen's look.
  P.setStringPref('btrtabs.corners', '0px'); await settle();
  const ess = document.querySelector('.zen-essentials-container .tabbrowser-tab .tab-background');
  if (ess) out.push(['essentials untouched', radius(ess) !== '0px', radius(ess)]);
  P.setStringPref('btrtabs.corners', 'zen');
  // The + highlight: its corners are always the tabs' corners; Wide or As Wide
  // as Tabs only set its width, kept in view. In its normal place it keeps Zen's width.
  for (const sticky of [true, false]) {
    P.setBoolPref('btrnewtab.sticky', sticky); await sleep(800);
    const tb = box(tabBg());
    P.setStringPref('btrnewtab.highlight', 'wide'); await settle();
    const wideBox = box(button());
    for (const corners of ['zen', '0px', '4px', '8px', '999px', 'custom']) {
      P.setStringPref('btrtabs.corners', corners);
      for (const width of ['wide', 'tabs']) {
        P.setStringPref('btrnewtab.highlight', width); await settle();
        const b = [radius(button()), box(button())], t = radius(tabBg());
        const wantBox = sticky && width === 'tabs' ? tb : wideBox;
        out.push([`sticky=${sticky} ${width} with Tab Corners ${corners}: the tabs' corners, ${sticky ? (width === 'tabs' ? "the tabs' width" : 'wide') : "Zen's width"}`,
          b[0] === t && b[1][0] === wantBox[0] && b[1][1] === wantBox[1], b, t, wantBox]);
      }
    }
    P.setStringPref('btrtabs.corners', 'zen');
    out.push([`sticky=${sticky} Wide reaches past the tabs: ${sticky}`, sticky ? wideBox[0] < tb[0] && wideBox[1] > tb[1] : true, wideBox, tb]);
  }
  P.setBoolPref('btrnewtab.sticky', true);
  for (const k of ['btrnewtab.highlight', 'btrtabs.border-radius', 'btrfolders.border-radius']) P.clearUserPref(k);
  await T.rebuild();
  return out;'''


def corners(s, js, full):
    js(FOLDER, True)
    for row in js(CORNERS):
        label, rest = row[0], row[1:]
        if label == 'Zen defaults':
            print('INFO', label, rest[0], flush=True)
        else:
            print(('PASS ' if rest[0] else 'FAIL ') + label, rest[1:], flush=True)


OPEN_SETTINGS = r"""
  let tab = gBrowser.tabs.find(t => t.linkedBrowser?.currentURI.spec.startsWith('about:preferences'));
  if (!tab) {
    tab = gBrowser.addTab('about:preferences#sineMods', {triggeringPrincipal: SP});
    await until(() => tab.linkedBrowser.contentDocument?.querySelector('.sineItem .sineItemConfigureButton'), 15000); await sleep(1500);
    tab.linkedBrowser.contentDocument.defaultView.gotoPref('paneSineMods'); await sleep(1500);
  }
  T.settingsTab = tab;
  const doc = tab.linkedBrowser.contentDocument;
  const item = [...doc.querySelectorAll('.sineItem')].find(i => i.textContent.includes('Even Better New Tab'));
  const d = item.querySelector('dialog'); if (!d.open) item.querySelector('.sineItemConfigureButton').click();
  await sleep(1000);
  T.sdoc = doc; T.sdialog = d;
  return true;"""

# The settings preview against the real sidebar, for several settings, with the
# settings page open in the selected tab (the sidebar stays laid out beside it).
# "selected tab" in the sidebar is then the settings tab itself. Prints PASS or FAIL.
PREVIEW = r"""
  const P = Services.prefs, doc = T.sdoc, out = [];
  const dialog = T.sdialog;
  out.push(['settings fit without sideways scrolling', dialog.clientWidth > 0
    && dialog.getBoundingClientRect().width <= 640 && dialog.scrollWidth <= dialog.clientWidth,
    dialog.getBoundingClientRect().width, dialog.scrollWidth]);
  const rel = (e, base) => { const r = e.getBoundingClientRect(), b = base.getBoundingClientRect();
    return [Math.round(r.left - b.left), Math.round(r.width), Math.round(r.height)]; };
  const strip = document.getElementById('tabbrowser-tabs');
  const visible = e => e && e.getBoundingClientRect().width > 0;
  const corners = cs => ['borderTopLeftRadius', 'borderTopRightRadius', 'borderBottomRightRadius', 'borderBottomLeftRadius'].map(c => cs[c]).join(' / ');
  const real = () => {
    const button = [document.getElementById('vertical-tabs-newtab-button'), ...document.querySelectorAll('#tabs-newtab-button')].find(visible);
    const tab = gBrowser.selectedTab.querySelector('.tab-background');
    const label = [...document.querySelectorAll('zen-workspace[active="true"] zen-folder > .tab-group-label-container')].find(visible);
    return [[rel(button, strip), corners(getComputedStyle(button))],
            [rel(tab, strip), corners(getComputedStyle(tab))],
            label ? [rel(label, strip), corners(getComputedStyle(label, '::before'))] : null].filter(Boolean);
  };
  const drawn = () => [...doc.querySelectorAll('#ebntb-preview .ebntb-shape')].map(s => [rel(s, s.parentNode), corners(doc.defaultView.getComputedStyle(s))]);
  const rows = () => Object.fromEntries(['btrnewtab-highlight', 'btrtabs-border-radius', 'btrfolders-border-radius']
    .map(id => [id, doc.getElementById(id)?.style.display]));
  out.push(['size boxes hidden at first, highlight shown (kept in view)',
    JSON.stringify(rows()) === JSON.stringify({'btrnewtab-highlight': 'flex', 'btrtabs-border-radius': 'none', 'btrfolders-border-radius': 'none'}), rows()]);
  const cases = [
    ['defaults', {}],
    ['tabs 999px, highlight as wide as tabs', {'btrtabs.corners': '999px', 'btrnewtab.highlight': 'tabs'}],
    ['tabs square, folders 4px, wide', {'btrtabs.corners': '0px', 'btrfolders.corners': '4px'}],
    ['tabs custom 6px', {'btrtabs.corners': 'custom', 'btrtabs.border-radius': '6px'}],
    ['keep in view off', {'btrnewtab.sticky': false, 'btrtabs.corners': '4px', 'btrnewtab.highlight': 'tabs'}],
    // Different corners on each side.
    ['uneven corners, as wide as tabs', {'btrtabs.corners': 'custom', 'btrtabs.border-radius': '4px 12px',
      'btrfolders.corners': 'custom', 'btrfolders.border-radius': '2px 14px 6px 0', 'btrnewtab.highlight': 'tabs'}],
    ['uneven corners, keep in view off', {'btrnewtab.sticky': false, 'btrtabs.corners': 'custom', 'btrtabs.border-radius': '3px 10px'}],
  ];
  const reset = ['btrtabs.corners', 'btrfolders.corners', 'btrnewtab.highlight', 'btrtabs.border-radius', 'btrfolders.border-radius'];
  for (const [name, prefs] of cases) {
    for (const k of reset) P.clearUserPref(k);
    P.setBoolPref('btrnewtab.sticky', true);
    for (const [k, v] of Object.entries(prefs)) typeof v === 'boolean' ? P.setBoolPref(k, v) : P.setStringPref(k, v);
    if (Object.keys(prefs).some(k => k.endsWith('border-radius'))) await T.rebuild();
    await sleep(1200);
    const r = real(), p = drawn();
    out.push([name, JSON.stringify(r) === JSON.stringify(p), r, p]);
  }
  P.setStringPref('btrtabs.corners', 'custom'); await sleep(300);
  out.push(['Custom shows its size box', rows()['btrtabs-border-radius'] === 'flex', rows()]);
  P.setBoolPref('btrnewtab.sticky', false); await sleep(300);
  out.push(['Keep in View off hides New Tab Button Highlight', rows()['btrnewtab-highlight'] === 'none', rows()]);
  P.setBoolPref('btrnewtab.sticky', true); await sleep(300);
  out.push(['Keep in View on shows it again', rows()['btrnewtab-highlight'] === 'flex', rows()]);
  P.setBoolPref('zen.view.sidebar-expanded', false); await sleep(800);
  const sample = doc.getElementById('ebntb-preview');
  const fits = () => [...sample.querySelectorAll('.ebntb-shape')].every(s => s.scrollWidth <= s.clientWidth + 1);
  out.push(['collapsed preview uses icons only', !sample.hidden && fits()
    && sample.querySelector('.ebntb-icon') && !sample.querySelector('.ebntb-shape span:not(.ebntb-icon)')]);
  P.setBoolPref('zen.view.sidebar-expanded', true); await sleep(800);
  P.setBoolPref('zen.tabs.show-newtab-vertical', false); await sleep(700);
  out.push(['hidden button keeps the tab preview', !sample.hidden && !sample.querySelector('.ebntb-plus')
    && sample.textContent.includes('Weekly plan') && fits()]);
  P.setBoolPref('zen.tabs.show-newtab-vertical', true); await sleep(700);
  out.push(['restoring the button restores its preview', !!sample.querySelector('.ebntb-plus') && fits()]);
  // Loaded a second time (as a Sine reload can do), then unloaded.
  const w = doc.defaultView, count = () => [doc.querySelectorAll('#ebntb-preview').length, doc.querySelectorAll('#ebntb-settings-style').length];
  Services.scriptloader.loadSubScript('chrome://sine/content/7f126d94-71d0-4c21-9de6-64f933edf185/settings-preview.uc.js', w);
  await sleep(600);
  out.push(['loaded twice: one preview, one style', JSON.stringify(count()) === '[1,1]', count()]);
  // Unloaded while two Custom choices are on: their boxes stay shown, the
  // folder's stays hidden (what the conditions give now, not what was there first).
  P.setBoolPref('btrnewtab.sticky', false); P.setStringPref('btrtabs.corners', 'custom');
  P.setStringPref('btrfolders.corners', 'zen'); await sleep(300);
  w.__evenBetterNewTabSettings.stop();
  out.push(['unloaded: nothing left', JSON.stringify(count()) === '[0,0]' && !w.__evenBetterNewTabSettings, count()]);
  const want = {'btrnewtab-highlight': 'none', 'btrtabs-border-radius': 'flex', 'btrfolders-border-radius': 'none'};
  out.push(['unloaded: size boxes keep what their conditions give', JSON.stringify(rows()) === JSON.stringify(want), rows()]);
  Services.scriptloader.loadSubScript('chrome://sine/content/7f126d94-71d0-4c21-9de6-64f933edf185/settings-preview.uc.js', w);
  await sleep(600);
  for (const k of reset) P.clearUserPref(k);
  P.setBoolPref('btrnewtab.sticky', true); await T.rebuild(); await sleep(800);
  return out;"""

# The preview's colours next to the real ones (resolved the same way).
PREVIEW_COLOURS = r"""const shapes = [...T.sdoc.querySelectorAll('#ebntb-preview .ebntb-shape')], cs = e => getComputedStyle(e);
  const probe = document.createElement('div');
  probe.style.cssText = 'position:absolute;width:0;height:0;background:var(--toolbarbutton-background-color-hover, var(--toolbarbutton-hover-background))';
  document.getElementById('tabbrowser-tabs').appendChild(probe); const hover = cs(probe).backgroundColor; probe.remove();
  const w = T.sdoc.defaultView, side = T.sdoc.querySelector('#ebntb-preview .ebntb-sidebar');
  return {hover: [hover, w.getComputedStyle(shapes[0]).backgroundColor],
          selected: [cs(gBrowser.selectedTab.querySelector('.tab-background')).backgroundColor, w.getComputedStyle(shapes[1]).backgroundColor],
          behind: [getComputedStyle(document.getElementById('zen-browser-background'), '::after').backgroundColor, w.getComputedStyle(side).backgroundColor],
          text: [cs(gBrowser.selectedTab).color, w.getComputedStyle(side).color]};"""

PREVIEW_BOX = r"""const p = T.sdoc.getElementById('ebntb-preview').getBoundingClientRect(), w = T.sdoc.defaultView;
  return {x: w.mozInnerScreenX + p.left, y: w.mozInnerScreenY + p.top, w: p.width, h: p.height};"""


# The folder row's fill with the real pointer on it, next to the preview's folder.
FOLDER_FILL = r"""const label = [...document.querySelectorAll('zen-workspace[active="true"] zen-folder > .tab-group-label-container')].find(e => e.getBoundingClientRect().width);
  const cs = getComputedStyle(label, '::before'), shape = [...T.sdoc.querySelectorAll('#ebntb-preview .ebntb-shape')][2];
  const ps = T.sdoc.defaultView.getComputedStyle(shape);
  const range = document.createRange(); range.selectNodeContents(label.querySelector('.tab-group-label'));
  const textAt = Math.round(range.getBoundingClientRect().left - label.getBoundingClientRect().left);
  const drawnAt = Math.round(shape.lastChild.getBoundingClientRect().left - shape.getBoundingClientRect().left);
  // Zen's folder icon: where it sits, and each SVG part's computed paint.
  const svg = label.querySelector('.tab-group-folder-icon svg'), copy = shape.querySelector('svg');
  const at = (e, base) => { const r = e.getBoundingClientRect(), b = base.getBoundingClientRect();
    return [r.left - b.left, r.top - b.top, r.width, r.height].map(v => Math.round(v * 10) / 10); };
  // The outer SVG's offset and display are its placement (measured above; the
  // copy is placed absolutely, which makes it a block), not its paint.
  const PAINT = ['fill', 'fill-opacity', 'stroke', 'stroke-width', 'stroke-opacity', 'opacity', 'filter', 'stop-color', 'visibility'];
  const paint = (root, win) => [root, ...root.querySelectorAll('*')].map((e, i) => {
    const c = win.getComputedStyle(e);
    return [e.localName, ...PAINT.map(n => c.getPropertyValue(n)), ...(i ? ['transform', 'display'].map(n => c.getPropertyValue(n)) : [])].join(' ');
  });
  const icon = {real: svg && [at(svg, label), paint(svg, window)], drawn: copy && [at(copy, shape), paint(copy, T.sdoc.defaultView)]};
  return {real: [cs.backgroundColor, cs.backgroundImage, textAt], drawn: [ps.backgroundColor, ps.backgroundImage, drawnAt],
          hovered: label.matches(':hover'), icon};"""


def folder_fill(js):
    r = js("""const l = [...document.querySelectorAll('zen-workspace[active="true"] zen-folder > .tab-group-label-container')].find(e => e.getBoundingClientRect().width).getBoundingClientRect();
              return [l.left + l.width * 0.7, l.top + l.height / 2];""")
    pointer([{'type': 'pointerMove', 'x': int(r[0]), 'y': int(r[1]), 'duration': 0}])
    got = js('await sleep(900); ' + FOLDER_FILL)
    pointer([{'type': 'pointerMove', 'x': 700, 'y': 400, 'duration': 0}])
    icon = got.pop('icon')
    ok = got['hovered'] and got['real'] == got['drawn']
    print(('PASS ' if ok else 'FAIL ') + 'folder fill and name position equal the real folder under the pointer', got, flush=True)
    ok = bool(icon['real']) and icon['real'] == icon['drawn']
    print(('PASS ' if ok else 'FAIL ') + "folder icon: Zen's own, same place, size and paint", icon['real'] and icon['real'][0],
          icon['drawn'] and icon['drawn'][0], flush=True)
    if not ok and icon['real'] and icon['drawn']:
        for real, drawn in zip(icon['real'][1], icon['drawn'][1]):
            if real != drawn:
                print('   real ', real, '\n   drawn', drawn, flush=True)


def short_sidebar(s, js, full):
    js(FOLDER, False)
    js("""gNavToolbox.style.width = '230px';
        T.essentials = T.tabs.slice(20, 32);
        for (const tab of T.essentials) gZenPinnedTabManager.addToEssentials(tab);
        T.hit = el => {
            const r = el.getBoundingClientRect();
            return r.height > 0 && el.contains(document.elementFromPoint(r.x + r.width/2, r.y + r.height/2));
        };
        await sleep(800);
        if (!T.essentials.every(t => t.hasAttribute('zen-essential'))) throw Error('Missing Essentials');
        gBrowser.selectedTab = T.essentials.at(-1);
        await sleep(500);
        if (!T.hit(gBrowser.selectedTab)) throw Error('Selected Essential hidden before resize');
        window.resizeTo(1040, 505);
        await sleep(700);
        if (!T.hit(gBrowser.selectedTab)) throw Error('Selected Essential hidden after resize');
        return true;""")
    for expanded in (True, False):
        for top in (True, False):
            result = js("""
                const p = Services.prefs;
                p.setBoolPref('zen.view.sidebar-expanded', arguments[0]);
                p.setBoolPref('zen.view.show-newtab-button-top', arguments[1]);
                p.setBoolPref('zen.tabs.show-newtab-vertical', false);
                await sleep(650);
                const hidden = [...document.querySelectorAll('#vertical-tabs-newtab-button,#tabs-newtab-button')]
                    .every(e => !T.rect(e).w);
                p.setBoolPref('zen.tabs.show-newtab-vertical', true);
                await sleep(650);
                const checks = [hidden, T.hit(T.button())];
                if (!arguments[0]) {
                    const tab = T.tabs[3];
                    const row = T.rect(tab), stack = T.rect(tab.querySelector('.tab-stack'));
                    const icon = T.rect(tab.querySelector('.tab-icon-stack'));
                    const sidebar = T.sidebar();
                    checks.push(stack.w <= row.w + 1,
                        Math.abs(icon.x + icon.w / 2 - (sidebar.x + sidebar.w / 2)) <= 1);
                    for (const section of [T.pinned(), T.normal()]) {
                        checks.push(section.scrollWidth <= section.clientWidth + 1);
                    }
                }
                for (const t of [T.essentials.at(-1), T.essentials[0]]) {
                    gBrowser.selectedTab = t; await sleep(450);
                    checks.push(T.hit(t) && T.hit(T.button()));
                }
                const moved = gBrowser.selectedTab;
                gZenPinnedTabManager.removeEssentials(moved);
                // Zen 1.27 animates the unpinning before the list scrolls.
                await T.until(() => T.hit(moved), 2000); await sleep(200);
                checks.push(!moved.pinned && gBrowser.selectedTab === moved && T.hit(moved));
                T.essentials.at(-1).parentElement.scrollTop = 0;
                gZenPinnedTabManager.addToEssentials(moved);
                await T.until(() => T.hit(moved), 2000); await sleep(200);
                checks.push(moved.hasAttribute('zen-essential') && gBrowser.selectedTab === moved && T.hit(moved));
                gBrowser.selectedTab = T.tabs[3];
                gBrowser.selectedBrowser.focus();
                await sleep(450);
                for (const t of [T.folder.querySelector('.tab-group-label-container'), T.tabs[3]]) {
                    t.scrollIntoView({block: 'nearest', behavior: 'instant'}); await sleep(250);
                    checks.push(T.hit(t) && T.hit(T.button()));
                }
                return checks;""", expanded, top)
            name = f"short-{'expanded' if expanded else 'collapsed'}-{'top' if top else 'bottom'}"
            print(('PASS ' if all(result) else 'FAIL ') + name, result, flush=True)
            if full:
                s.grab(SCRATCH / (name + '.png'), crop=(0, 0, 250, 505))
            if not all(result):
                raise AssertionError(name)


def preview(s, js, full):
    js(FOLDER, False)
    js('gBrowser.selectedTab = T.tabs[3]; await sleep(300); T.pinned().scrollTop = 0; T.normal().scrollTop = 0; await sleep(500); return 1;')
    js(OPEN_SETTINGS)
    js('gBrowser.selectedTab = T.settingsTab; await sleep(800); return 1;')
    for row in js(PREVIEW):
        print(('PASS ' if row[1] else 'FAIL ') + row[0], row[2:], flush=True)
    folder_fill(js)
    # Pictures of the preview for checking by eye, light then dark.
    for theme in (0, 1):
        js(f"""for (const k of ['browser.theme.toolbar-theme', 'browser.theme.content-theme']) Services.prefs.setIntPref(k, 2);
               Services.prefs.setIntPref('ui.systemUsesDarkTheme', {theme}); gBrowser.selectedTab = T.settingsTab; await sleep(1500); return 1;""")
        print('theme', theme, js(PREVIEW_COLOURS), flush=True)
        folder_fill(js)
        r = js(PREVIEW_BOX)
        s.grab(SCRATCH / f'preview-{"dark" if theme else "light"}.png', crop=(r['x'] - 8, r['y'] - 8, 380, r['h'] + 16))
    js("""Services.prefs.setIntPref('ui.systemUsesDarkTheme', 0);
          for (const k of ['browser.theme.toolbar-theme', 'browser.theme.content-theme']) Services.prefs.setIntPref(k, 1);
          gBrowser.selectedTab = T.tabs[3]; await sleep(800); return 1;""")
    print('preview-light.png, preview-dark.png in', SCRATCH, flush=True)


# Settings a user of 1.0.7 might have, plus the dropdown defaults Sine writes when
# its settings page is built before the script's first run. Started with these,
# the script must move them to the dropdowns (the old choices win over the
# defaults) and clear the old checkboxes. The Zen-style highlight becomes As Wide
# as Tabs, and since 1.0.9 its corners follow the 18px tabs. A button size typed
# but not in use stays as it is.
OLD_PREFS = {'btrtabs.enable-border-radius': True, 'btrtabs.border-radius': '18px',
             'btrfolders.enable-border-radius': True, 'btrfolders.border-radius': '4px',
             'btrnewtab.zen-hover': True, 'btrnewtab.border-radius': '23px',
             'btrtabs.corners': 'zen', 'btrfolders.corners': 'zen', 'btrnewtab.highlight': 'wide'}


def migration(s, js, full):
    r = js('''const P = Services.prefs, has = n => P.prefHasUserValue(n);
              const tab = T.tabs[3].querySelector('.tab-background'), b = T.button();
              const folder = document.querySelector('zen-folder > .tab-group-label-container');
              return {tabs: P.getStringPref('btrtabs.corners', ''), folders: P.getStringPref('btrfolders.corners', ''),
                      highlight: P.getStringPref('btrnewtab.highlight', ''), tabSize: P.getStringPref('btrtabs.border-radius', ''),
                      buttonSize: P.getStringPref('btrnewtab.border-radius', ''),
                      old: ['btrtabs.enable-border-radius', 'btrfolders.enable-border-radius', 'btrnewtab.zen-hover', 'btrnewtab.enable-border-radius'].filter(has),
                      tabRadius: getComputedStyle(tab).borderTopLeftRadius,
                      folderRadius: folder ? getComputedStyle(folder, '::before').borderTopLeftRadius : null,
                      button: getComputedStyle(b).borderTopLeftRadius,
                      sameWidth: Math.round(b.getBoundingClientRect().left) === Math.round(tab.getBoundingClientRect().left),
                      medium: getComputedStyle(b).getPropertyValue('--border-radius-medium').trim()};''')
    ok = ((r['tabs'], r['folders'], r['highlight'], r['tabSize'], r['buttonSize'], r['old'])
          == ('custom', '4px', 'tabs', '18px', '23px', [])
          and (r['tabRadius'], r['button'], r['sameWidth']) == ('18px', '18px', True))
    print(('PASS ' if ok else 'FAIL ') + 'migration at startup, Sine defaults written first', r, flush=True)


# A 1.0.8 user with "Tab Width, Custom Corners" (12px) and Rounded tabs, started
# with 1.0.9: the choice becomes As Wide as Tabs and the corners follow the tabs.
OLD_PREFS_108 = {'btrnewtab.highlight': 'tabs-custom', 'btrnewtab.border-radius': '12px',
                 'btrtabs.corners': '8px', 'btrfolders.corners': 'zen'}


def migration_108(s, js, full):
    r = js('''const P = Services.prefs, tab = T.tabs[3].querySelector('.tab-background'), b = T.button();
              return {highlight: P.getStringPref('btrnewtab.highlight', ''), size: P.getStringPref('btrnewtab.border-radius', ''),
                      tab: getComputedStyle(tab).borderTopLeftRadius, button: getComputedStyle(b).borderTopLeftRadius,
                      sameWidth: Math.round(b.getBoundingClientRect().left) === Math.round(tab.getBoundingClientRect().left)};''')
    ok = r == {'highlight': 'tabs', 'size': '12px', 'tab': '8px', 'button': '8px', 'sameWidth': True}
    print(('PASS ' if ok else 'FAIL ') + '1.0.8 Tab Width, Custom Corners at startup: As Wide as Tabs, the tabs\' corners', r, flush=True)


HOVER = '''const b = T.button(), tab = T.tabs[3].querySelector('.tab-background');
  const rb = b.getBoundingClientRect(), rt = tab.getBoundingClientRect();
  return {button: [rb.left, rb.right, getComputedStyle(b).borderRadius], tab: [rt.left, rt.right, getComputedStyle(tab).borderRadius]};'''


def hover_highlight(s, js, full):
    """The same rows twice with the pointer on the + button: New Tab Button Highlight
    "Wide" (the default), then "As Wide as Tabs"."""
    js('gBrowser.selectedTab = T.tabs[3]; await sleep(300); T.pinned().scrollTop = 0; T.normal().scrollTop = 0; await sleep(500); return 1;')
    r = js('''const pinned = [...T.pinned().querySelectorAll('tab')].filter(t => t.checkVisibility());
              const top = pinned[pinned.length - 1].getBoundingClientRect().top;
              const b = T.button().getBoundingClientRect(), d = T.tabs[3].getBoundingClientRect();
              return {top, bottom: d.bottom, button: [b.left + b.width / 2, b.top + b.height / 2]};''')
    crop = (0, r['top'] - 6, 280, r['bottom'] - r['top'] + 14)
    pointer([{'type': 'pointerMove', 'x': int(r['button'][0]), 'y': int(r['button'][1]), 'duration': 0}])
    js('await sleep(600); return 1;')
    a, b = SCRATCH / 'hover-off.png', SCRATCH / 'hover-on.png'
    print('wide', js(HOVER), flush=True)
    s.grab(a, crop=crop)
    js("Services.prefs.setStringPref('btrnewtab.highlight', 'tabs'); await sleep(800); return 1;")
    print("as wide as tabs", js(HOVER), flush=True)
    s.grab(b, crop=crop)
    if full:
        s.grab(SCRATCH / 'hover-highlight-full.png')
    pointer([{'type': 'pointerMove', 'x': 700, 'y': 400, 'duration': 0}])
    js("Services.prefs.clearUserPref('btrnewtab.highlight'); await sleep(500); return 1;")
    side_by_side(a, b, OUT / 'hover-highlight.png')


def zen_setting_top(s, js, full):
    r = js('''openPreferences(); let w;
              await until(() => (w = Services.wm.getMostRecentWindow('Zen:Settings')) && w.gZenSettingsWindow && w.document.readyState === 'complete', 15000);
              await sleep(1500); w.gZenSettingsWindow.showPane('appearance'); await sleep(1200);
              const toggle = w.document.querySelector('[data-pref="zen.view.show-newtab-button-top"]');
              const g = toggle.closest('.zen-settings-group').getBoundingClientRect();
              return {x: w.mozInnerScreenX + g.left, y: w.mozInnerScreenY + g.top, w: g.width, h: g.height,
                      win: [w.screenX, w.screenY, w.outerWidth, w.outerHeight], on: toggle.pressed};''')
    print(r, flush=True)
    grab(s, 'zen-setting-top.png', (r['x'] - 12, r['y'] - 12, r['w'] + 24, r['h'] + 24), full)
    js("Services.wm.getMostRecentWindow('Zen:Settings')?.close(); await sleep(800); window.focus(); return 1;")


def mod_settings(s, js, full):
    js(FOLDER, True)  # so the preview at the top shows a folder too
    # The defaults, as a new user sees them.
    r = js('''for (const k of ['btrnewtab.highlight', 'btrtabs.corners', 'btrfolders.corners',
                             'btrnewtab.border-radius', 'btrtabs.border-radius', 'btrfolders.border-radius']) {
                Services.prefs.clearUserPref(k); }
              const tab = gBrowser.addTab('about:preferences#sineMods', {triggeringPrincipal: SP});
              gBrowser.selectedTab = tab;
              const doc = () => tab.linkedBrowser.contentDocument;
              await until(() => doc()?.querySelector('.sineItem .sineItemConfigureButton'), 15000); await sleep(1500);
              doc().defaultView.gotoPref('paneSineMods'); await sleep(1500);
              const item = [...doc().querySelectorAll('.sineItem')].find(i => i.textContent.includes('Even Better New Tab'));
              item.querySelector('.sineItemConfigureButton').click(); await sleep(1200);
              const d = item.querySelector('dialog'), g = d.getBoundingClientRect(), cw = doc().defaultView;
              return {x: cw.mozInnerScreenX + g.left, y: cw.mozInnerScreenY + g.top, w: g.width, h: g.height, open: d.open};''')
    print(r, flush=True)
    grab(s, 'mod-settings.png', (r['x'] - 2, r['y'] - 2, r['w'] + 4, r['h'] + 4), full)


def load_png(path):
    """Read back a PNG written by zenshot (8-bit RGB, filter type 0 on every row)."""
    import numpy as np
    data = Path(path).read_bytes()
    w, h = struct.unpack('>II', data[16:24])
    pos, idat = 8, b''
    while pos < len(data):
        n, tag = struct.unpack('>I4s', data[pos:pos + 8])
        if tag == b'IDAT':
            idat += data[pos + 8:pos + 8 + n]
        pos += 12 + n
    return np.frombuffer(zlib.decompress(idat), 'u1').reshape(h, 1 + w * 3)[:, 1:].reshape(h, w, 3)


def side_by_side(a, b, out, gap=24):
    import numpy as np
    left, right = load_png(a), load_png(b)
    h = max(left.shape[0], right.shape[0])
    bg = left[0, 0]
    canvas = np.empty((h, left.shape[1] + gap + right.shape[1], 3), 'u1')
    canvas[:] = bg
    canvas[:left.shape[0], :left.shape[1]] = left
    canvas[:, left.shape[1] + gap // 2 - 1:left.shape[1] + gap // 2 + 1] = (bg.astype(int) * 0.8).astype('u1')
    canvas[:right.shape[0], left.shape[1] + gap:] = right
    _png(out, canvas.shape[1], h, canvas.tobytes())
    print(f'{out.name} {canvas.shape[1]}x{h}', flush=True)


# Without Sine's JavaScript (sine.allow-unsafe-js off) the script never moves older
# settings, so the CSS alone must keep each old highlight's width and give the +
# the tabs' corners: 1.0.8's choices, and 1.0.7's checkboxes as Sine left them.
NO_JS = r'''
  const P = Services.prefs, out = [];
  const tabBg = () => T.tabs[3].querySelector('.tab-background');
  const radius = el => getComputedStyle(el).borderTopLeftRadius;
  const box = el => { const r = el.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right)]; };
  const button = () => P.getBoolPref('btrnewtab.sticky') ? T.button()
    : [...document.querySelectorAll('#tabs-newtab-button')].find(b => b.getBoundingClientRect().width);
  out.push(['the script did not run (1.0.7 values still there)', P.prefHasUserValue('btrnewtab.zen-hover') && P.prefHasUserValue('btrtabs.enable-border-radius')]);
  const set = prefs => { for (const [k, v] of Object.entries(prefs)) typeof v === 'boolean' ? P.setBoolPref(k, v) : P.setStringPref(k, v); };
  const old = {'btrtabs.enable-border-radius': false, 'btrnewtab.enable-border-radius': false, 'btrnewtab.zen-hover': false};
  // Wide's own place, for comparison.
  set({...old, 'btrtabs.corners': 'zen', 'btrnewtab.highlight': 'wide'}); await sleep(400);
  const wide = box(button()), tabs = box(tabBg());
  const cases = [
    ['1.0.8 Tab Width, Custom Corners, Rounded tabs', {...old, 'btrtabs.corners': '8px', 'btrnewtab.highlight': 'tabs-custom'}, 'tabs', '8px'],
    ["1.0.8 Tab Width, Zen's Corners, Zen's Default tabs", {...old, 'btrtabs.corners': 'zen', 'btrnewtab.highlight': 'tabs'}, 'tabs', null],
    ['1.0.8 Wide, Custom Corners, Square tabs', {...old, 'btrtabs.corners': '0px', 'btrnewtab.highlight': 'custom'}, 'wide', '0px'],
    ["1.0.7 rounded tabs 18px, own + roundness, Zen-style highlight (Sine's defaults in the new menus)",
     {'btrtabs.enable-border-radius': true, 'btrnewtab.enable-border-radius': true, 'btrnewtab.zen-hover': true, 'btrtabs.corners': 'zen', 'btrnewtab.highlight': 'wide'}, 'tabs', '18px'],
    ['1.0.7 rounded tabs 18px, own + roundness, no Zen-style highlight',
     {'btrtabs.enable-border-radius': true, 'btrnewtab.enable-border-radius': true, 'btrnewtab.zen-hover': false, 'btrtabs.corners': 'zen', 'btrnewtab.highlight': 'wide'}, 'wide', '18px'],
    ['1.0.7 Zen-style highlight, new menus never shown (nothing stored)',
     {'btrtabs.enable-border-radius': false, 'btrnewtab.enable-border-radius': false, 'btrnewtab.zen-hover': true}, 'tabs', null],
  ];
  for (const sticky of [true, false]) {
    P.setBoolPref('btrnewtab.sticky', sticky); await sleep(800);
    for (const [label, prefs, width, corner] of cases) {
      if (label.includes('nothing stored')) { set(prefs); P.clearUserPref('btrtabs.corners'); P.clearUserPref('btrnewtab.highlight'); }
      else set(prefs);
      await sleep(400);
      const b = button(), t = tabBg(), got = [radius(b), box(b)], tr = radius(t);
      const wantBox = sticky ? (width === 'tabs' ? tabs : wide) : null;
      const ok = got[0] === tr && (corner === null || tr === corner) && (!wantBox || (got[1][0] === wantBox[0] && got[1][1] === wantBox[1]));
      out.push([`kept in view ${sticky}: ${label}: the tabs' corners${sticky ? ', ' + (width === 'tabs' ? "the tabs' width" : 'wide') : ''}`, ok, got, tr, wantBox]);
    }
  }
  P.setBoolPref('btrnewtab.sticky', true);
  return out;'''
NO_JS_PREFS = {'sine.allow-unsafe-js': False, 'btrtabs.border-radius': '18px', 'btrnewtab.border-radius': '23px',
               'btrtabs.enable-border-radius': True, 'btrnewtab.zen-hover': True, 'btrnewtab.enable-border-radius': True}


def no_js(s, js, full):
    for row in js(NO_JS):
        print(('PASS ' if row[1] else 'FAIL ') + row[0], row[2:], flush=True)


# A percentage Custom Size (here 40% / 8px) is measured against each shape's own
# box. Prints the drawn horizontal and vertical corner radius of the tab and the +,
# in pixels: As Wide as Tabs matches the tab exactly; Wide is a little wider, so
# its curve is a little longer (documented in the README).
PERCENT = r'''
  const P = Services.prefs, out = [];
  const used = el => { const cs = getComputedStyle(el), r = el.getBoundingClientRect();
    const [h, v = h] = cs.borderTopLeftRadius.split(' ');
    const px = (x, size) => x.endsWith('%') ? parseFloat(x) / 100 * size : parseFloat(x);
    return [Math.round(px(h, r.width) * 10) / 10, Math.round(px(v, r.height) * 10) / 10, Math.round(r.width * 10) / 10]; };
  P.setStringPref('btrtabs.border-radius', '40% / 8px'); await T.rebuild();
  P.setStringPref('btrtabs.corners', 'custom');
  for (const width of ['tabs', 'wide']) {
    P.setStringPref('btrnewtab.highlight', width); await sleep(400);
    const t = used(T.tabs[3].querySelector('.tab-background')), b = used(T.button());
    out.push([width, t, b]);
  }
  for (const k of ['btrtabs.corners', 'btrtabs.border-radius', 'btrnewtab.highlight']) P.clearUserPref(k);
  await T.rebuild();
  return out;'''


def percent(s, js, full):
    rows = js(PERCENT)
    for width, tab, button in rows:
        same = tab[:2] == button[:2]
        print(('PASS ' if same or width == 'wide' else 'FAIL ') + f"40% / 8px, {width}: tab [h, v, width] {tab}, + {button}"
              + ('' if width != 'wide' else f" (Wide: {'same' if same else 'differs, as documented'})"), flush=True)


SHOTS = {'probe': probe, 'bottom': bottom, 'press': press, 'folder-edges': folder_edges,
         'sticky-demo': sticky_demo, 'collapsed-sidebar': collapsed_sidebar,
         'tall-pinned': tall_pinned, 'roundness': roundness, 'hover-highlight': hover_highlight,
         'zen-setting-top': zen_setting_top,
         'mod-settings': mod_settings, 'corners': corners, 'migration': migration, 'preview': preview,
         'migration-108': migration_108, 'no-js': no_js, 'percent': percent, 'short-sidebar': short_sidebar}
CHECKS = {'bottom', 'press', 'folder-edges', 'corners', 'migration', 'preview', 'migration-108', 'no-js', 'percent', 'short-sidebar'}


def main():
    names = [a for a in sys.argv[1:] if not a.startswith('--')]
    full = '--full' in sys.argv
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), Handler)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{srv.server_address[1]}'
    OUT.mkdir(exist_ok=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    display = os.environ.get('ZENSHOT_DISPLAY', '127.0.0.1:95')
    prefs = dict(PREFS, **OLD_PREFS) if names == ['migration'] else \
        dict(PREFS, **OLD_PREFS_108) if names == ['migration-108'] else \
        dict(PREFS, **NO_JS_PREFS) if names == ['no-js'] else PREFS
    if 'press' in names:
        prefs = {**prefs, 'zen.urlbar.replace-newtab': True}
    with Screen(size=(1280, 800), scale=2, display=display) as s, s.zen('ntb-shots', mods=[REPO], prefs=prefs) as z:
        z.ready()
        ZEN.append(z)
        time.sleep(2)
        js = lambda body, *a: z.m.chrome(WRAP % body, *a)
        z.m.chrome(LIB)
        js('T.base = arguments[0]; window.moveTo(0, 0); window.resizeTo(1280, 800); await sleep(800); return true;', base)
        js(SETUP)
        for name in names or [n for n in SHOTS if n != 'probe' and n not in CHECKS]:
            SHOTS[name](s, js, full)
    srv.shutdown()


if __name__ == '__main__':
    main()
