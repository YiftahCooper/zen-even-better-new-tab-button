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

With no shot names it captures all of them, in order. --full also saves each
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
        return [T.button().matches(":active"), getComputedStyle(T.button()).transform, getComputedStyle(i).transform];'''), flush=True)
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
    grab(s, 'collapsed-sidebar.png', (r['x'], r['top'] - 12, r['w'], min(r['bottom'], r['top'] + 470) - r['top'] + 12), full)
    js("Services.prefs.setBoolPref('zen.view.sidebar-expanded', true); await sleep(1500); T.normal().scrollTop = 0; return 1;")


FOLDER = r'''
  if (!T.folder) {
    T.folder = gZenFolders.createFolder(T.tabs.slice(4, 19), {label: 'Reading', renameFolder: false});
    await sleep(1200);
  }
  T.folder.collapsed = arguments[0]; await sleep(1200);
  return 1;
'''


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
    """Two crops side by side: the roundness settings off, then button and tabs at 18px.
    The pointer rests on the + button so its (rounded) highlight shows."""
    js(FOLDER, True)
    js('gBrowser.selectedTab = T.tabs[3]; await sleep(300); T.pinned().scrollTop = 0; T.normal().scrollTop = 0; await sleep(500); return 1;')
    r = js('''const p = T.pinned().getBoundingClientRect(), n = T.normal().getBoundingClientRect();
              const b = T.button().getBoundingClientRect();
              return {top: p.top, bottom: n.top + 2 * 40 + 4, button: [b.left + b.width / 2, b.top + b.height / 2]};''')
    crop = (0, r['top'] - 6, 280, r['bottom'] - r['top'] + 6)
    pointer([{'type': 'pointerMove', 'x': int(r['button'][0]), 'y': int(r['button'][1]), 'duration': 0}])
    js('await sleep(600); return 1;')
    a, b = SCRATCH / 'round-off.png', SCRATCH / 'round-on.png'
    print('radius off', js(RADII), flush=True)
    s.grab(a, crop=crop)
    js('''for (const k of ['btrnewtab', 'btrtabs']) {
            Services.prefs.setStringPref(k + '.border-radius', '18px');
            Services.prefs.setBoolPref(k + '.enable-border-radius', true); }
          await T.rebuild(); await sleep(400); return 1;''')
    print('radius on', js(RADII), flush=True)
    s.grab(b, crop=crop)
    pointer([{'type': 'pointerMove', 'x': 700, 'y': 400, 'duration': 0}])
    if full:
        s.grab(SCRATCH / 'roundness-full.png')
    js('''for (const k of ['btrnewtab', 'btrtabs', 'btrfolders']) Services.prefs.setBoolPref(k + '.enable-border-radius', false);
          await T.rebuild(); return 1;''')
    side_by_side(a, b, OUT / 'roundness.png')


HOVER = '''const b = T.button(), tab = T.tabs[3].querySelector('.tab-background');
  const rb = b.getBoundingClientRect(), rt = tab.getBoundingClientRect();
  return {button: [rb.left, rb.right, getComputedStyle(b).borderRadius], tab: [rt.left, rt.right, getComputedStyle(tab).borderRadius]};'''


def hover_highlight(s, js, full):
    """The same rows twice with the pointer on the + button: Zen-style highlight off
    (the default), then on."""
    js('gBrowser.selectedTab = T.tabs[3]; await sleep(300); T.pinned().scrollTop = 0; T.normal().scrollTop = 0; await sleep(500); return 1;')
    r = js('''const pinned = [...T.pinned().querySelectorAll('tab')].filter(t => t.checkVisibility());
              const top = pinned[pinned.length - 1].getBoundingClientRect().top;
              const b = T.button().getBoundingClientRect(), d = T.tabs[3].getBoundingClientRect();
              return {top, bottom: d.bottom, button: [b.left + b.width / 2, b.top + b.height / 2]};''')
    crop = (0, r['top'] - 6, 280, r['bottom'] - r['top'] + 14)
    pointer([{'type': 'pointerMove', 'x': int(r['button'][0]), 'y': int(r['button'][1]), 'duration': 0}])
    js('await sleep(600); return 1;')
    a, b = SCRATCH / 'hover-off.png', SCRATCH / 'hover-on.png'
    print('zen-hover off', js(HOVER), flush=True)
    s.grab(a, crop=crop)
    js("Services.prefs.setBoolPref('btrnewtab.zen-hover', true); await sleep(800); return 1;")
    print('zen-hover on', js(HOVER), flush=True)
    s.grab(b, crop=crop)
    if full:
        s.grab(SCRATCH / 'hover-highlight-full.png')
    pointer([{'type': 'pointerMove', 'x': 700, 'y': 400, 'duration': 0}])
    js("Services.prefs.clearUserPref('btrnewtab.zen-hover'); await sleep(500); return 1;")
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
    # Roundness switched on so the size boxes show; sizes back to their defaults.
    r = js('''for (const k of ['btrnewtab', 'btrtabs', 'btrfolders']) {
                Services.prefs.clearUserPref(k + '.border-radius');
                Services.prefs.setBoolPref(k + '.enable-border-radius', true); }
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


SHOTS = {'probe': probe, 'sticky-demo': sticky_demo, 'collapsed-sidebar': collapsed_sidebar,
         'tall-pinned': tall_pinned, 'roundness': roundness, 'hover-highlight': hover_highlight,
         'zen-setting-top': zen_setting_top,
         'mod-settings': mod_settings}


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
    with Screen(size=(1280, 800), scale=2, display=display) as s, s.zen('ntb-shots', mods=[REPO], prefs=PREFS) as z:
        z.ready()
        ZEN.append(z)
        time.sleep(2)
        js = lambda body, *a: z.m.chrome(WRAP % body, *a)
        z.m.chrome(LIB)
        js('T.base = arguments[0]; window.moveTo(0, 0); window.resizeTo(1280, 800); await sleep(800); return true;', base)
        js(SETUP)
        for name in names or [n for n in SHOTS if n != 'probe']:
            SHOTS[name](s, js, full)
    srv.shutdown()


if __name__ == '__main__':
    main()
