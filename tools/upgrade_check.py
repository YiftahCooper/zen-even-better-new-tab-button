#!/usr/bin/env python3
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.
"""Does anyone's sidebar change when 1.0.7 settings are upgraded to 1.0.8?

Written for 1.0.8 and kept as its record. Since 1.0.9 the + button's corners follow
Tab Corners on purpose, so run against 1.0.9 its button rows differ wherever the
button's corners differed from the tabs'; tools/highlight_compare.py compares
1.0.8 and 1.0.9 instead.

Runs a disposable Zen twice, one at a time:
  1. with 1.0.7 (the `main` branch, extracted with git archive into
     .backup-scratch/ntb-1.0.7) and each combination of the old settings,
     measuring the + button, a tab and a folder;
  2. with this checkout and the same old settings. For each combination Sine
     first builds its settings page (which writes the dropdown defaults, as it
     can before the script's first run). With that page still open, as when a mod
     is updated from it, the script is loaded twice in a row, which runs the
     migration; the page's dropdowns must then show the migrated choices (value,
     label and the selected item of the menu). Then
     the same measurements, and once more after another load. Every measurement
     must equal 1.0.7's.

Both runs give Zen's own corners values no setting of the mod uses: 11px for
Zen's rounder corners (--border-radius-medium) and 5px for Zen's own button in
its normal place (the same variable, set on that button only; zen-tabs.css draws
it with that, so the mod's own rules still win). A choice that forced any other
value on the button, where 1.0.7 left Zen's, then shows up as a difference.

  ZENSHOT_DISPLAY=127.0.0.1:94 python3 tools/upgrade_check.py [ref]

Uses the helpers of readme_screenshots.py; prints PASS or FAIL per combination.
"""
import itertools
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
from zenshot import Screen  # noqa: E402  (readme_screenshots puts TOOLS on sys.path)

REPO = rs.REPO
MOD_ID = '7f126d94-71d0-4c21-9de6-64f933edf185'
# Zen's own corners, changed to values the mod never uses (see the docstring).
ZEN_LOOK = r'''
  const s = document.createElement('style');
  s.textContent = `#navigator-toolbox { --border-radius-medium: 11px !important; }
    #tabs-newtab-button.toolbarbutton-1 { --border-radius-medium: 5px !important; }`;
  document.documentElement.appendChild(s); await sleep(500);
  const visible = e => e && e.getBoundingClientRect().width > 0;
  const own = [...document.querySelectorAll('#tabs-newtab-button')];
  return {medium: getComputedStyle(T.button()).getPropertyValue('--border-radius-medium').trim(),
          ownButton: own.map(b => getComputedStyle(b).borderTopLeftRadius)};'''
SIZES = {'btrnewtab.border-radius': '12px', 'btrtabs.border-radius': '8px', 'btrfolders.border-radius': '8px'}
LEGACY = ['btrnewtab.enable-border-radius', 'btrnewtab.zen-hover',
          'btrtabs.enable-border-radius', 'btrfolders.enable-border-radius']
NEW = ['btrnewtab.highlight', 'btrtabs.corners', 'btrfolders.corners']


def combinations():
    """(name, bool prefs, string prefs) for each old combination worth telling apart."""
    out = []
    for custom, zen, sticky, tabs in itertools.product([False, True], [False, True], [True, False], [None, '4px']):
        bools = {'btrnewtab.enable-border-radius': custom, 'btrnewtab.zen-hover': zen, 'btrnewtab.sticky': sticky}
        strings = dict(SIZES)
        if tabs:
            bools['btrtabs.enable-border-radius'] = True
            bools['btrfolders.enable-border-radius'] = True
            strings.update({'btrtabs.border-radius': tabs, 'btrfolders.border-radius': '18px'})
        name = (f"own corners {'on' if custom else 'off'}, Zen highlight {'on' if zen else 'off'}, "
                f"kept in view {'on' if sticky else 'off'}, tab/folder corners {tabs + '/18px' if tabs else 'off'}")
        out.append((name, bools, strings))
    # Button sizes with several values, which 1.0.7 accepted, and blank, invalid
    # and keyword sizes: drawn as typed on the button in its normal place, and as
    # 1.0.7's checked size (8px for anything it rejects) when kept in view.
    for radius, zen, sticky in itertools.product(['4px / 12px', '10px 3px', '', 'nonsense', 'inherit'],
                                                 [False, True], [True, False]):
        out.append((f"own corners {radius}, Zen highlight {'on' if zen else 'off'}, kept in view {'on' if sticky else 'off'}",
                    {'btrnewtab.enable-border-radius': True, 'btrnewtab.zen-hover': zen, 'btrnewtab.sticky': sticky},
                    dict(SIZES, **{'btrnewtab.border-radius': radius})))
    for tab, folder in [('0', '4px'), ('8px', '0px'), ('18px', '8px'), ('3px 9px', '2px 12px'),
                        ('inherit', 'inherit'), ('', 'nonsense')]:
        out.append((f'tab corners {tab}, folder corners {folder}',
                    {'btrtabs.enable-border-radius': True, 'btrfolders.enable-border-radius': True, 'btrnewtab.sticky': True},
                    dict(SIZES, **{'btrtabs.border-radius': tab, 'btrfolders.border-radius': folder})))
    return out


MEASURE = r'''
  const P = Services.prefs, visible = e => e && e.getBoundingClientRect().width > 0;
  const corners = cs => ['borderTopLeftRadius', 'borderTopRightRadius', 'borderBottomRightRadius', 'borderBottomLeftRadius'].map(c => cs[c]).join(' ');
  const box = e => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right), Math.round(r.height)]; };
  const button = P.getBoolPref('btrnewtab.sticky', true) ? T.button()
    : [...document.querySelectorAll('#tabs-newtab-button')].find(visible);
  const tab = T.tabs[3].querySelector('.tab-background');
  const folder = [...document.querySelectorAll('zen-workspace[active="true"] zen-folder')].find(f => visible(f.querySelector('.tab-group-label-container')));
  const label = folder.querySelector(':scope > .tab-group-label-container');
  return {button: [box(button), corners(getComputedStyle(button))],
          tab: [box(tab), corners(getComputedStyle(tab))],
          folder: [corners(getComputedStyle(label, '::before')), corners(getComputedStyle(label, '::after')),
                   box(label.querySelector('.tab-group-folder-icon')), box(label.querySelector('.tab-group-label'))],
          group: corners(getComputedStyle(folder.querySelector(':scope > .tab-group-container')))};'''

APPLY = r'''
  const [bools, strings, clearNew] = arguments, P = Services.prefs;
  for (const k of [...%s, ...(clearNew ? %s : [])]) P.clearUserPref(k);
  for (const [k, v] of Object.entries(strings)) P.setStringPref(k, v);
  for (const [k, v] of Object.entries(bools)) P.setBoolPref(k, v);
  await T.rebuild();   // the size variables, as Sine builds them when a window opens
  gBrowser.selectedTab = T.tabs[3]; await sleep(900);
  return true;''' % (json.dumps(LEGACY), json.dumps(NEW))

# Sine builds its settings page (writing the dropdown defaults it finds unset);
# with the page still open this mod's window script loads twice in a row,
# migrating; then what the page's dropdowns show is read and the page closed.
SINE_FIRST_THEN_MIGRATE = r'''
  const P = Services.prefs;
  const tab = gBrowser.addTab('about:preferences#sineMods', {triggeringPrincipal: SP});
  gBrowser.selectedTab = tab;
  const doc = () => tab.linkedBrowser.contentDocument;
  await until(() => doc()?.querySelector('.sineItem .sineItemConfigureButton'), 15000); await sleep(800);
  doc().defaultView.gotoPref('paneSineMods');
  await until(() => doc().getElementById('btrtabs-corners'), 15000); await sleep(800);
  const defaults = %s.filter(k => P.prefHasUserValue(k)).map(k => k + '=' + P.getStringPref(k));
  const load = () => Services.scriptloader.loadSubScript('chrome://sine/content/%s/newtab-layout.uc.mjs', window);
  load(); load(); await sleep(300);
  const shown = Object.fromEntries(%s.map(k => {
    const list = doc().getElementById(k.replaceAll('.', '-'))?.querySelector('menulist');
    const item = list && [...list.querySelectorAll('menuitem')].find(i => i.getAttribute('value') === P.getStringPref(k, ''));
    return [k, [list?.getAttribute('value'), P.getStringPref(k, ''), list?.getAttribute('label') === item?.getAttribute('label'),
                list?.selectedItem?.getAttribute('value')]];
  }));
  gBrowser.removeTab(tab); gBrowser.selectedTab = T.tabs[3]; await sleep(2000);
  const prefs = Object.fromEntries([...%s, ...%s, 'btrnewtab.border-radius'].filter(k => P.prefHasUserValue(k))
    .map(k => [k, P.getPrefType(k) === P.PREF_BOOL ? P.getBoolPref(k) : P.getStringPref(k)]));
  return {defaults, prefs, shown};''' % (json.dumps(NEW), MOD_ID, json.dumps(NEW), json.dumps(NEW), json.dumps(LEGACY))

SECOND_LOAD = r'''
  Services.scriptloader.loadSubScript('chrome://sine/content/%s/newtab-layout.uc.mjs', window);
  await sleep(1500); return true;''' % MOD_ID


def run(mod_dir, label, measure_all):
    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), rs.Handler)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{srv.server_address[1]}'
    display = os.environ.get('ZENSHOT_DISPLAY', '127.0.0.1:95')
    try:
        with Screen(size=(1280, 800), scale=1, display=display) as s, \
                s.zen('ntb-upgrade-' + label, mods=[mod_dir], prefs=dict(rs.PREFS, **SIZES)) as z:
            z.ready()
            rs.ZEN[:] = [z]
            time.sleep(2)
            js = lambda body, *a: z.m.chrome(rs.WRAP % body, *a)
            z.m.chrome(rs.LIB)
            js('T.base = arguments[0]; window.moveTo(0, 0); window.resizeTo(1280, 800); await sleep(800); return true;', base)
            js(rs.SETUP)
            js(rs.FOLDER, False)
            look = js(ZEN_LOOK)
            ok = look['medium'] == '11px' and '5px' in look['ownButton']
            print(('PASS ' if ok else 'FAIL ') + f"{label}: Zen's corners set to 11px and its own button to 5px", look, flush=True)
            return measure_all(js)
    finally:
        srv.shutdown()


def main():
    ref = next((a for a in sys.argv[1:] if not a.startswith('--')), 'main')
    old = REPO / '.backup-scratch' / 'ntb-1.0.7'
    shutil.rmtree(old, ignore_errors=True)
    old.mkdir(parents=True)
    archive = subprocess.run(['git', '-C', str(REPO), 'archive', ref], check=True, capture_output=True).stdout
    subprocess.run(['tar', '-x', '-C', str(old)], input=archive, check=True)
    print('1.0.7 from', ref, json.loads((old / 'theme.json').read_text())['version'], flush=True)
    combos = combinations()

    def before(js):
        out = []
        for name, bools, strings in combos:
            js(APPLY, bools, strings, True)
            out.append(js(MEASURE))
        return out

    def after(js):
        out = []
        for name, bools, strings in combos:
            js(APPLY, bools, strings, True)
            info = js(SINE_FIRST_THEN_MIGRATE)
            first = js(MEASURE)
            js(SECOND_LOAD)
            out.append((info, first, js(MEASURE)))
        return out

    a = run(old, 'old', before)
    b = run(REPO, 'new', after)
    failed = 0
    for (name, _, _), was, (info, now, again) in zip(combos, a, b):
        shown_ok = all(v == p == selected and label for v, p, label, selected in info['shown'].values())
        ok = was == now == again and len(info['defaults']) == len(NEW) and shown_ok
        failed += not ok
        print(('PASS ' if ok else 'FAIL ') + name, '->', info['prefs'], flush=True)
        if not ok:
            print('   1.0.7 ', was, '\n   1.0.8 ', now, '\n   again ', again, '\n   Sine wrote first:', info['defaults'],
                  '\n   open page shows [value, saved, label matches, selected item]:', info['shown'], flush=True)
    print(f'{len(combos) - failed}/{len(combos)} combinations look the same after the upgrade', flush=True)
    shutil.rmtree(old, ignore_errors=True)
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
