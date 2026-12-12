#!/usr/bin/env python3
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.
"""The + button's highlight next to the tabs, 1.0.8 against this checkout (1.0.9).

Runs a disposable Zen twice, one at a time: with 1.0.8 (a git ref, default `main`,
extracted into .backup-scratch/ntb-old) and with this checkout. Both runs get the
same 1.0.8 settings for each combination (New Tab Button Highlight, Tab Corners,
Keep in View); the script is then loaded again, which runs this checkout's
migration (1.0.8's has nothing to do). With the pointer on the + button it measures
the button and the selected tab below it and grabs the same crop, in light and in
dark Zen. Prints, per combination, whether the button looks the same, and writes
side-by-side sheets (1.0.8 left, 1.0.9 right) to the output folder.

  ZENSHOT_DISPLAY=127.0.0.1:94 ZENSHOT_TOOLS=<Zen-Mods>/development/tools \
      .backup-scratch/venv/bin/python tools/highlight_compare.py <out dir> [ref]
"""
import json
import os
import shutil
import socketserver
import subprocess
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import readme_screenshots as rs  # noqa: E402
from zenshot import Screen  # noqa: E402

REPO = rs.REPO
MOD_ID = '7f126d94-71d0-4c21-9de6-64f933edf185'
BUTTON_SIZE = '12px'   # the size typed for 1.0.8's Custom Corners choices
TAB_CORNERS = [('zen', "Zen's Default tabs"), ('8px', 'Rounded (8 px) tabs'), ('0px', 'Square tabs')]
OLD_NAMES = {'wide': 'Wide (Default)', 'tabs': "Tab Width, Zen's Corners",
             'custom': f'Wide, Custom Corners {BUTTON_SIZE}', 'tabs-custom': f'Tab Width, Custom Corners {BUTTON_SIZE}'}
NEW_NAMES = {'wide': 'Wide (Default)', 'tabs': 'As Wide as Tabs'}


def combinations():
    out = []
    for highlight in ['wide', 'tabs', 'custom', 'tabs-custom']:
        for corners, _ in TAB_CORNERS:
            out.append({'sticky': True, 'highlight': highlight, 'corners': corners})
    # Not kept in view, the width choices change nothing (Zen's own button).
    for highlight in ['wide', 'custom']:
        for corners, _ in TAB_CORNERS:
            out.append({'sticky': False, 'highlight': highlight, 'corners': corners})
    return out


def key(c):
    return f"{'kept' if c['sticky'] else 'normal'}-{c['highlight']}-{c['corners']}"


APPLY = r'''
  const [c] = arguments, P = Services.prefs;
  P.setBoolPref('btrnewtab.sticky', c.sticky);
  P.setStringPref('btrnewtab.highlight', c.highlight);
  P.setStringPref('btrtabs.corners', c.corners);
  Services.scriptloader.loadSubScript('chrome://sine/content/%s/newtab-layout.uc.mjs', window);
  gBrowser.selectedTab = T.tabs[3]; T.pinned().scrollTop = 0; T.normal().scrollTop = 0;
  await sleep(900);
  const visible = e => e && e.getBoundingClientRect().width > 0;
  const button = c.sticky ? T.button() : [...document.querySelectorAll('#tabs-newtab-button')].find(visible);
  const b = button.getBoundingClientRect();
  return {highlight: P.getStringPref('btrnewtab.highlight'), button: [b.left + b.width / 2, b.top + b.height / 2]};''' % MOD_ID

MEASURE = r'''
  const visible = e => e && e.getBoundingClientRect().width > 0;
  const sticky = Services.prefs.getBoolPref('btrnewtab.sticky');
  const button = sticky ? T.button() : [...document.querySelectorAll('#tabs-newtab-button')].find(visible);
  const tab = T.tabs[3].querySelector('.tab-background');
  const m = e => { const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
    return [Math.round(r.left), Math.round(r.right), Math.round(r.height), cs.borderTopLeftRadius, cs.borderBottomRightRadius]; };
  const b = button.getBoundingClientRect(), t = T.tabs[3].getBoundingClientRect();
  const layer = getComputedStyle(button, '::after');
  const bg = (layer.content === 'none' ? getComputedStyle(button) : layer).backgroundColor;
  return {button: m(button), tab: m(tab), hovered: button.matches(':hover'), bg,
          crop: [0, Math.round(b.top) - 4, 278, Math.round(t.bottom - b.top) + 12]};'''

THEME = r'''
  const [dark] = arguments, P = Services.prefs;
  for (const k of ['browser.theme.toolbar-theme', 'browser.theme.content-theme']) P.setIntPref(k, dark ? 2 : 1);
  P.setIntPref('ui.systemUsesDarkTheme', dark ? 1 : 0); await sleep(1500); return true;'''


def run(mod_dir, label, shots):
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), rs.Handler)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{srv.server_address[1]}'
    display = os.environ.get('ZENSHOT_DISPLAY', '127.0.0.1:95')
    results = {}
    try:
        prefs = dict(rs.PREFS, **{'btrnewtab.border-radius': BUTTON_SIZE})
        with Screen(size=(1280, 800), scale=2, display=display) as s, \
                s.zen('ntb-compare-' + label, mods=[mod_dir], prefs=prefs) as z:
            z.ready()
            rs.ZEN[:] = [z]
            time.sleep(2)
            js = lambda body, *a: z.m.chrome(rs.WRAP % body, *a)
            z.m.chrome(rs.LIB)
            js('T.base = arguments[0]; window.moveTo(0, 0); window.resizeTo(1280, 800); await sleep(800); return true;', base)
            js(rs.SETUP)
            for dark in (False, True):
                js(THEME, dark)
                for c in combinations():
                    rs.pointer([{'type': 'pointerMove', 'x': 700, 'y': 400, 'duration': 0}])
                    applied = js(APPLY, c)
                    x, y = applied['button']
                    rs.pointer([{'type': 'pointerMove', 'x': int(x), 'y': int(y), 'duration': 0}])
                    m = js('await sleep(700); ' + MEASURE)
                    name = f"{key(c)}-{'dark' if dark else 'light'}"
                    path = shots / f'{label}-{name}.png'
                    s.grab(path, crop=tuple(m['crop']))
                    results[name] = dict(m, highlight=applied['highlight'])
            rs.pointer([{'type': 'pointerMove', 'x': 700, 'y': 400, 'duration': 0}])
    finally:
        srv.shutdown()
    return results


def font(size):
    from PIL import ImageFont
    for path in ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size)


def sheet(rows, out, title):
    """rows: [(row label, old png, new png, old caption, new caption)]. Columns 1.0.8 | 1.0.9."""
    from PIL import Image, ImageDraw
    cells = [(label, Image.open(a).convert('RGB'), Image.open(b).convert('RGB'), ca, cb) for label, a, b, ca, cb in rows]
    w = max(max(x.width for _, x, _, _, _ in cells), max(y.width for _, _, y, _, _ in cells))
    head, gap, cap, pad = 64, 28, 40, 24
    rowh = [max(x.height, y.height) + cap + 44 for _, x, y, _, _ in cells]
    W, H = pad * 2 + w * 2 + gap, head + sum(rowh) + pad
    bg = cells[0][1].getpixel((2, 2))
    dark = sum(bg) < 384
    ink, soft = ((235, 235, 235), (170, 170, 170)) if dark else ((20, 20, 20), (90, 90, 90))
    img = Image.new('RGB', (W, H), bg)
    d = ImageDraw.Draw(img)
    d.text((pad, 18), title, fill=ink, font=font(26))
    d.text((pad, head - 4), '1.0.8 (now)', fill=soft, font=font(22))
    d.text((pad + w + gap, head - 4), '1.0.9 (this build)', fill=soft, font=font(22))
    y = head + 30
    for (label, a, b, ca, cb), h in zip(cells, rowh):
        d.text((pad, y), label, fill=ink, font=font(24))
        y += 34
        img.paste(a, (pad, y))
        img.paste(b, (pad + w + gap, y))
        d.text((pad, y + a.height + 6), ca, fill=soft, font=font(20))
        d.text((pad + w + gap, y + b.height + 6), cb, fill=soft, font=font(20))
        y += h - 34
    img.save(out)
    print('sheet', out, img.size, flush=True)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    out = Path(args[0]).resolve()
    ref = args[1] if len(args) > 1 else 'main'
    out.mkdir(parents=True, exist_ok=True)
    shots = REPO / '.backup-scratch' / 'compare'
    shutil.rmtree(shots, ignore_errors=True)
    shots.mkdir(parents=True)
    old = REPO / '.backup-scratch' / 'ntb-old'
    shutil.rmtree(old, ignore_errors=True)
    old.mkdir(parents=True)
    archive = subprocess.run(['git', '-C', str(REPO), 'archive', ref], check=True, capture_output=True).stdout
    subprocess.run(['tar', '-x', '-C', str(old)], input=archive, check=True)
    print('old from', ref, json.loads((old / 'theme.json').read_text())['version'], flush=True)
    a = run(old, 'old', shots)
    b = run(REPO, 'new', shots)
    (shots / 'measurements.json').write_text(json.dumps({'old': a, 'new': b}, indent=1))
    changed = []
    for c in combinations():
        name = key(c) + '-light'
        was, now = a[name], b[name]
        same = was['button'] == now['button']
        if not same:
            changed.append(key(c))
        print(('SAME    ' if same else 'CHANGED ') + key(c), 'hovered', was['hovered'], now['hovered'],
              '\n   1.0.8', was['button'], 'tab', was['tab'], '\n   1.0.9', now['button'], 'tab', now['tab'],
              now['highlight'], flush=True)
    print(f'{len(changed)} of {len(combinations())} combinations change:', changed, flush=True)

    def caption(c, version, m):
        r = m['button'][3]
        if not c['sticky']:
            return f"Zen's own width: corners {r}"
        if version == 'old':
            return f"{OLD_NAMES[c['highlight']]}: corners {r}"
        return f"{NEW_NAMES[m['highlight']]}: corners {r}"

    groups = {
        'wide': ('New Tab Button Highlight: Wide (Default)', lambda c: c['sticky'] and c['highlight'] == 'wide'),
        'tabwidth': ("Tab Width, Zen's Corners (1.0.8) / As Wide as Tabs (1.0.9)", lambda c: c['sticky'] and c['highlight'] == 'tabs'),
        'custom-wide': (f'Wide, Custom Corners {BUTTON_SIZE} (1.0.8) / Wide (1.0.9)', lambda c: c['sticky'] and c['highlight'] == 'custom'),
        'custom-tabwidth': (f'Tab Width, Custom Corners {BUTTON_SIZE} (1.0.8) / As Wide as Tabs (1.0.9)',
                            lambda c: c['sticky'] and c['highlight'] == 'tabs-custom'),
        'not-in-view': ('Keep in View off: Wide or Tab Width (1.0.8)', lambda c: not c['sticky'] and c['highlight'] == 'wide'),
        'not-in-view-custom': (f'Keep in View off: a Custom Corners choice {BUTTON_SIZE} (1.0.8)',
                               lambda c: not c['sticky'] and c['highlight'] == 'custom'),
    }
    labels = dict(TAB_CORNERS)
    for theme in ('light', 'dark'):
        for group, (title, pick) in groups.items():
            rows = []
            for c in filter(pick, combinations()):
                name = f'{key(c)}-{theme}'
                rows.append((labels[c['corners']], shots / f'old-{name}.png', shots / f'new-{name}.png',
                             caption(c, 'old', a[name]), caption(c, 'new', b[name])))
            sheet(rows, out / f'ntb-highlight-{group}-{theme}.png', title)
    shutil.rmtree(old, ignore_errors=True)


if __name__ == '__main__':
    main()
