# Verification record

## Zen 1.28b check (27 December 2026)

The main checks passed for 1.0.16 in fresh Linux Zen 1.28b profiles. `short-sidebar`
did not: it failed in two of three runs on 1.28b, and in both runs on 1.27.1b, always in
`short-expanded-bottom`. In a window 505 pixels high with the button at the bottom, a
selected tab taken out of Essentials stayed outside the visible list. It passed on 1.26b.
Not fixed: the tab is selected and only needs a scroll to appear. Start with `reveal()`
in `newtab-layout.uc.mjs` and Zen 1.27's unpinning animation.

## Version 1.0.16 (13 December 2026)

In fresh Linux Zen 1.26b profiles with Sine, the settings window shrank
from 948 to 640 CSS pixels on a wide display. At 760 × 570 with the
sidebar expanded, selecting Slightly Rounded for tabs and Custom Size for
folders left the size box accessible, including at 200% page zoom.
Run `tools/readme_screenshots.py mod-settings preview` to regenerate the
picture and compare the preview with the sidebar in both colour schemes.

## Version 1.0.15 (13 December 2026)

In disposable Linux Zen 1.26b, select a tab in a short folder, then a tab at the
bottom of a second folder containing 52 tabs. Close the first folder and press
Ctrl+Tab to return. With 1.0.14 the page appeared but the selected row stayed
above the visible list. Check the row at its top, centre and bottom after the
folder opens. Repeat with the tab in an open subfolder of a closed folder.

Both cases passed with this mod alone and with SuperPins and Better Zen Folders.
Closing a tab also scrolled back to a separate pinned tab in several steps, or
immediately with Reduced Motion. The two scrolling mods share one listener set.
Tests cover focus moving during an animation, cancellation and unload.

## Version 1.0.14 (13 December 2026)

On the scrolling +, 1.0.13 hid Zen's Paste & Search label. The clipboard icon
covered part of the preview and turned on press. A sliver of text remained
in the collapsed sidebar.

In disposable Linux Zen 1.26b, `tools/readme_screenshots.py press folder-edges
bottom` checked the Ctrl preview, release and normal clicks on both edges.
The separate `short-sidebar` run passed in both positions, open and collapsed.
With a local example URL on the private display's clipboard, Ctrl-click also
opened that URL with the sidebar narrow, collapsed, on the right and in a
right-to-left layout. The fixed button still uses Zen's normal New Tab action.

## Version 1.0.13 (12 December 2026)

In the collapsed sidebar, 1.0.12 added 4 pixels on either side of Zen's
48-pixel tab. The icon moved off center and a horizontal scrollbar appeared.
The extra spacing now applies only in the expanded sidebar.

In disposable Linux Zen 1.26b, run `tools/readme_screenshots.py short-sidebar`
on its own. The check measures icon centering and overflow in the pinned and
ordinary lists with the button in each position. The collapsed-width check
failed on 1.0.12. All four layouts passed with the fix. The separate
`press folder-edges bottom` checks also passed.

## Version 1.0.12 (12 December 2026)

Tested in disposable Linux Zen 1.26b profiles with Sine, alone and with the
other sidebar mods. These are lab checks. They do not cover every window
manager or theme.

- On 1.0.11 the fixed + stayed visible after it was turned off in Zen.
  With 12 Essentials, a 495-pixel window could give the pinned list no
  height. In the collapsed sidebar the icons could cover the + as well.
  Run `tools/readme_screenshots.py short-sidebar` on its own to exercise
  both placements, the hide setting, resizing and access to all three lists.
- A selected Essential stayed in view when shrinking and expanding the
  window and switching sidebar widths. Tested again with SuperPins placing
  Essentials at the bottom. The standard grid now scrolls with the wheel,
  and Ctrl+Page Up and Ctrl+Page Down revealed the newly selected icons.
- Adding the selected tab as the twelfth Essential used to hide it below
  the grid. Removing it could scroll to its temporary position during Zen's
  animation. Checked both directions, pinning, unpinning and adding a
  background tab while leaving the selected Essential visible.
- Checked 19 sequences of quick clicks, cancellations and tab switches in
  each of two toolbar layouts with Better Zen Folders. After dismissing any
  open prompt, the next regular + opened the requested page outside the
  folder in every case. The persistent lockup reported earlier was not
  reproduced.
- Checked the live preview with both sidebar widths, a narrow dialog and a
  mirrored interface. The collapsed sample used icons without clipped text,
  the mirrored folder name cleared its icon and hiding the + left the tab
  sample visible. Entering custom tab and folder sizes in Sine changed the
  matching corners in the sidebar and the preview.
- The `corners` check passed all 38 combinations. `preview bottom press`
  passed all 33 checks. The Node suite includes a late unload callback after
  a second copy of the mod has measured the tab area.

## Version 1.0.11 (12 December 2026)

Disposable Zen 1.26b on Linux, using a private Xvfb screen and the Sine fork.

- On 1.0.10, pressing 2 CSS pixels inside the left edge of a 392-pixel button
  moved that edge 9.8 pixels inward. Releasing the mouse missed the button.
  `tools/readme_screenshots.py press` now holds for 300 ms at both ends and
  checks the New Tab prompt opens. All eight cases passed, with the button at
  the top and bottom, fixed and scrolling. Only the highlight and + shrank.
- With ten mods loaded and a tab in a large folder selected, 20 mouse presses
  followed by typing a local address and pressing Enter opened ordinary tabs.
- Also checked 14 sequences involving the folder +, including dismissing the
  prompt, switching tabs and workspaces and closing a tab. The next regular +
  opened the address in a visible ordinary tab in every case. The reported
  lockup lasting until the user left a folder tab remains unexplained.
- In a scrolling folder, a regular + that reused the selected blank tab
  brought the row back into view for New Tab, a blank page and Home.
  Checked with SuperPins loaded before and after this mod.
- On closing a selected tab, returning to a distant folder tab used to
  jump 309 pixels in a single frame. The close test in Zen-Mods now checks
  the whole list as well as the closing row. It recorded 27 intermediate
  scroll positions going up, 12 going down, and none with Reduced Motion.
- On 1.0.10, Fully Rounded clipped both the icon and the text of the first
  tab in a tall folder. `tools/readme_screenshots.py folder-edges --full`
  checked the first and last icons of an outer and a nested folder. All four
  icons accepted hits and the complete labels were visible.
- In a mirrored Zen interface, the fixed top button used to shift 48 pixels
  out of the collapsed sidebar. The centre of the button now matches the
  centre of the list on either side, expanded or collapsed, top or bottom.
  All eight clicks opened the prompt. With Reduced Motion enabled the icon
  and highlight kept their normal size and the icon did not rotate in either
  fixed or scrolling mode.

## Version 1.0.10 (12 December 2026)

Bottom placement now reserves a separate row for the +. Earlier versions could
pass a click test while still drawing a tab under the button.

- In disposable Zen 1.26b on Linux, `tools/readme_screenshots.py bottom --full`
  placed the last tab 2 CSS pixels above the button with the sidebar expanded
  and collapsed. Both hit targets worked and the list matched the sidebar width.
- Real clicks and address entry worked from an open folder, both with this mod
  alone and with the other sidebar mods. With SuperPins 1.7.4 and three
  Essentials below the button, the new tab ended 7 CSS pixels above the +.
- The top placement, corner and preview checks still passed. These checks used
  a private virtual screen. Windows and everyday profiles were outside the test.

## Version 1.0.9

### The + highlight follows Tab Corners (2026-12-08)

Disposable Zen `1.25.1b` on Linux (Xvfb, Sine fork checkout), sidebar 280 px, 44
staged local tabs (3 pinned) and a staged folder. Run with
`tools/readme_screenshots.py corners`, `preview`, `migration`, `migration-108` and
`tools/highlight_compare.py`.

- `corners`: 38 PASS, no FAIL. For every Tab Corners choice (Zen's Default, 0, 4, 8, 999 px,
  Custom 6 px) and both widths, kept in view and not, the + button's computed corner
  equals the selected tab's (Zen's Default: 14 px, Zen's `--border-radius-medium`).
  Kept in view, Wide spans x 4-276 and As Wide as Tabs x 9-271 (the tab's box); not
  kept in view the button keeps Zen's x 11-269 with either choice.
- `preview`: 20 PASS, no FAIL (including the folder fill and icon checks). The preview's button, tab and folder match the real sidebar
  (offset, size, all four corners) in seven combinations, including uneven custom
  corners kept in view and not; colours equal in light and dark. New Tab Button
  Highlight is shown on opening while kept in view, hidden when Keep in View is
  turned off, shown again when it is turned on; loading twice leaves one preview,
  unloading removes it and leaves the rows as their conditions give.
- `migration` (1.0.7 settings with Sine's defaults written first): Zen-style
  highlight became As Wide as Tabs, the + corner 18 px like the custom 18 px tabs,
  the unused 23 px button size kept, old checkboxes cleared. PASS.
- `migration-108` (1.0.8 Tab Width, Custom Corners 12 px, tabs Rounded 8 px, at
  startup): As Wide as Tabs, + corner 8 px like the tabs, same left edge, the 12 px
  size kept in prefs. PASS.
- `highlight_compare.py` (1.0.8 from `main` against this checkout, the script loaded
  again after each 1.0.8 setting so the migration runs): 18 combinations, light and
  dark. 3 look the same (Wide with Rounded 8 px tabs, Tab Width with Zen's Default
  tabs, not kept in view with Zen's Default tabs); in the other 15 only the + corner
  changed, to the tab's corner. The width never changed.
- Unit: 15 Python tests, 26 Node tests.

### Review fixes: without Sine's JavaScript, and % sizes (2026-12-09)

Same setup. `corners` 38 PASS, `preview` 20 PASS, `migration` PASS, `migration-108`
PASS again after the CSS change.

- `no-js` (Sine's JavaScript off, so nothing is moved): 13 PASS. Kept in view, 1.0.8's
  Tab Width, Custom Corners and Tab Width, Zen's Corners keep the tabs' width (x 9-271),
  Wide, Custom Corners stays wide (x 4-276); 1.0.7's Zen-style highlight keeps the
  tabs' width, also with Sine's Wide default stored in the new menu; in every case the
  + has the tabs' corners, including tabs still rounded by 1.0.7's checkbox (18 px).
  Not kept in view, the + has the tabs' corners in all six cases. The same check on
  the earlier 1.0.9 CSS (`d4f2db8`) gave 6 FAIL: Tab Width, Custom Corners and the
  Zen-style highlight went wide, and with 1.0.7's checkboxes the + had 8 px or 0 px
  corners next to 18 px tabs.
- `percent` (Custom Size `40% / 8px`): tab 104.8 x 8 px on a 262 px box; As Wide as
  Tabs + the same; Wide + 108.8 x 8 px on its 272 px box. Not kept in view the button
  is 258 px wide, so the same size gives it 103.2 px (computed, not measured). Large radii scaled to fit can
  differ too. The README says the curve can differ slightly; it does not promise an
  exact match.
- Known limit, documented in the README, not fixed: without Sine's JavaScript, a
  profile with both 1.0.7's Zen-style highlight still on (`btrnewtab.zen-hover`) and a
  Wide chosen in 1.0.8 gets the tabs' width, because Sine stores `wide` both for the
  default and for a chosen Wide and the stylesheet can't tell them apart (the script's
  migration, when it runs, gives As Wide as Tabs in the same case). Needs Sine's
  scripts off plus settings from both versions. Fix for the user: set
  `btrnewtab.zen-hover` to `false` in `about:config`. The `no-js` case "1.0.7
  Zen-style highlight (Sine's defaults in the new menus)" is this stored state.
- Unit: 15 Python tests, 26 Node tests.

## Version 1.0.8

### One control per thing, settings preview, migration (2026-12-08)

Disposable Zen `1.25.1b` on Linux (Xvfb, pinned Sine fixture), light theme unless
stated, sidebar 280 px, 44 staged local tabs (3 pinned) and a staged folder. Run with
`tools/readme_screenshots.py corners`, `preview` and `migration`, and
`tools/upgrade_check.py`.

- Zen's own corners with every choice at its default: tabs 14 px, folder rows 14 px;
  the kept-in-view button 8 px, x 4-276 (Wide), tab highlights x 9-271.
- Tab Corners and Folder Corners: each of Zen's Default, 0, 4, 8, 999 px and Custom
  (6 px / 10 px typed) gave exactly that computed corner on a tab and on a folder
  row's `::before`. Essentials kept Zen's corners with Tab Corners on Square.
- New Tab Button Highlight, kept in view: Wide 8 px at x 4-276; Tab Width, Zen's
  Corners 14 px (Zen's `--border-radius-medium`) at x 9-271 (the tab's box), still
  14 px when Tab Corners is 4 px; Custom Corners 12 px at x 4-276; Tab Width, Custom
  Corners 12 px at x 9-271. Not kept in view (Zen's own button, x 11-269): Wide and
  Tab Width, Zen's Corners both Zen's own 14 px, also with Tab Corners 4 px; both
  Custom Corners choices 12 px, width unchanged.
- Settings preview against the real sidebar in seven combinations (defaults; tabs
  999 px with Tab Width, Zen's Corners; folders 4 px with Custom Corners 12 px; tabs
  Custom 6 px; not kept in view with tabs 4 px and Tab Width, Zen's Corners; uneven corners, tabs
  `4px 12px`, folders `2px 14px 6px 0`, button Tab Width with `3px 10px`, kept in view
  and not): the drawn + button, tab and folder had the same left offset, width, height
  and all four corners as the real ones in every case. Colours (hover, selected tab,
  background, text) equal the real computed values in light and dark Zen; light-mode
  screen pixels match the sidebar's (233, 217 hover, 246/249/251 selected). The
  folder's fill and the position of its name equal the real folder's with the real
  pointer on it, in light and dark. Zen's folder icon is drawn from the sidebar's own
  SVG: same position and size (x 4, y 5, 28 x 28 in the row), and every SVG part has
  the real part's computed fill, stroke, opacity, filter and transform, in light and
  dark. With no folder in the sidebar the folder row is left out. Unloaded with
  Tab Width, Custom Corners and Tab Corners Custom on, those two size boxes stayed
  shown and the folder's stayed hidden (what their conditions give).
- Sine bug found: with the size boxes conditioned on their dropdowns, Sine's dialog
  still showed all three on first opening (it runs the condition check before the
  row is on the page). With `settings-preview.uc.js` they are hidden at first and
  the Tab Corner Size box appears when Tab Corners is set to Custom Size.
- Migration on a real startup with 1.0.7 prefs (tabs custom 18px, folders custom
  4px, Zen-style highlight on, own button corners off with 23px typed) and the
  dropdown defaults Sine writes already set (as if its page had been built first):
  Tab Corners Custom with 18px kept, Folder Corners 4 px, highlight Tab Width, Zen's
  Corners, the unused 23px kept, old checkboxes cleared. The tab drew 18 px; the
  button drew Zen's 14 px at the tab's width, as in 1.0.7.
- `tools/upgrade_check.py`: 42 combinations of 1.0.7 settings (own button corners,
  Zen-style highlight, kept in view, each on and off, with and without custom tab and
  folder corners; own button corners `4px / 12px`, `10px 3px`, blank, `nonsense` and
  `inherit` with the Zen-style highlight and kept in view each on and off; plus six
  tab/folder sizes including uneven ones, `inherit`, blank and `nonsense`), first in Zen with 1.0.7 and then with 1.0.8, where Sine built its
  settings page (writing all three dropdown defaults) before each migration and the
  page stayed open while the script loaded twice in a row; the page's three
  dropdowns then showed the migrated value, its label and the menu's selected item
  in all 42. Button box and corners, tab box
  and corners, folder `::before`/`::after` corners, folder icon and name positions
  and the folder's group corners were identical to 1.0.7 in all 42, and unchanged by
  a second load of the script. Both runs set Zen's corners to values the mod never
  uses (`--border-radius-medium` 11 px, and 5 px on Zen's own button in its normal
  place), so a forced corner shows as a difference: the previous build (`0b118b3`,
  which wrote 14px for the Zen-style highlight with custom tab corners) failed 2 of
  the 20 this way (11 px and 5 px in 1.0.7, 14 px after).
- The settings script loaded a second time into the same page leaves one preview and
  one style; unloading it removes both and the display it set on the size boxes.
- `python -m unittest` (17) and the Node runtime tests (24, including every 1.0.7
  combination, defaults written first, and a second run) pass.
- Not tested: real Windows window geometry, a workspace with a gradient theme (the
  preview copies the background layer's colour and gradient, unmeasured), the Zen
  1.25 separate settings window (checked in the about:preferences tab), and use next
  to other mods for 1.0.8.

## Version 1.0.7

### Zen-style highlight setting (2026-12-07)

Disposable Zen `1.25.1b` on Linux (Xvfb, pinned Sine fixture), light and dark,
sidebar 280 px, 8 staged local tabs (2 pinned).

- Measured: stock Zen without the mod puts its in-list New Tab button at
  x 7-273 with 14 px corners, the same as its tab highlights. With this mod and
  the new setting off, the sticky button is x 4-276 with 8 px corners (unchanged
  from 1.0.6); the tab highlights are x 9-271 (the original mod's 4 px tab
  margin). With the setting on, the button is x 9-271 with 14 px corners, lined
  up with the tab highlights. Switching the setting applies at once.
- Collapsed sidebar: the button stays centred (48 px wide) with the setting on.
- Custom New Tab roundness still wins: with the setting on and a 4px custom
  roundness, the button had 4px corners; switching custom roundness off gave
  14px. (Before 1.0.7 `theme.json` did not name `preferences.json`, so a staged
  test profile never got Sine's `--btrnewtab-border-radius` variable; Sine's real
  installer finds the file by name.)
- Sine's settings dialog hides the new checkbox while **Keep the New Tab Button
  Visible While Tabs Scroll** is off, and shows it again when it is on.
- Settings labels in Title Case; `python -m unittest` and the Node runtime tests pass.

### Review fixes (2026-12-07)

Disposable Zen `1.25.1b` on Linux, Sine fixture, sticky button on, sidebar expanded.

- Custom New Tab roundness with the Zen-style highlight on and off: `8px`, `4px`,
  `12px 4px` and `50%` were used as typed. An empty box, spaces, `abc` and a unitless
  `4` gave 8px corners. The old declaration with the same empty value gave 0px.
  Custom roundness off gave 14px (Zen-style on) and 8px (off).
- `tools/readme_screenshots.py hover-highlight` rebuilt `assets/hover-highlight.png`:
  off, the button spans x 4-276 with 8px corners; on, x 9-271 with 14px corners, the
  same as the tab highlight below it.
- Licence scope: `NOTICE`, a note after the stylesheet's extension line, and an MPL
  header in `newtab-layout.uc.mjs`. Unit tests check the note and the 8px fallback.

## Previous: version 1.0.6

### Re-check on Zen 1.25.1b (2026-12-07)

Disposable Zen `1.25.1b` (Firefox 161.0.1) on Linux, drawn on a private Xvfb
screen, pinned Sine fixture, 40 staged local tabs (3 pinned), no code change.

- Proven there: the + button stays above the ordinary list while it scrolls;
  a 15-tab open pinned folder scrolls in its own area and leaves the button plus
  two ordinary tabs visible; selecting a scrolled-off tab scrolls it into view;
  collapsed sidebar (button centred), sidebar on the right (open and collapsed),
  compact mode, dark mode; switching **Keep the New Tab button visible** off and
  on live restores Zen's own button; loading the script twice leaves one style
  element and one shared owner; after a restart with an open tall folder the
  button sat directly above the ordinary list. Also staged together with Better Zen Folders, Zen Icons, Glance
  Bubbles and Glance Controls from Zen-Mods: same layout.
- Not re-proven: drag edge-scrolling (real tab drags do not start on Xvfb; unit
  tests still cover it), Windows window geometry, very short windows with many
  Essentials, the owner's everyday profile.
- Observed: the sticky button's hover highlight is 5px wider on each side and
  less rounded (8px) than Zen's own in-list button and the tabs (14px). Reported
  to the owner as a question, not changed.

### Drag edge-scrolling for the ordinary list (2026-11-13)

Disposable headless Zen `1.24.1b` (Gecko `159.0.1`) with the pinned Sine
fixture, 80 tabs, ordinary list 582 px tall and scrolled to 1500 px. Synthetic
`dragover` events were sent every 50 ms for 600 ms at each point; the table is
how far the list scrolled up.

| Mods loaded | Middle | Top edge | 40 px in | New Tab row above |
| --- | --- | --- | --- | --- |
| NTB 1.0.5 + SuperPins 1.7.3 (published) | 0 | 0 | 0 | 0 |
| NTB 1.0.6 + SuperPins 1.7.4 | 0 | 922 | 176 | 992 |
| NTB 1.0.6 + SuperPins 1.7.3 | 0 | 929 | 176 | 970 |
| NTB 1.0.5 + SuperPins 1.7.4 | 0 | 918 | 174 | 985 |

In the mixed rows the shared object reported version 2 with both owners, so
the newer copy took over. Unit tests cover the slow/fast strips, stopping at
the top, the takeover and unload forwarding. Not proven: the feel of a real
mouse drag in an everyday profile.

## Version 1.0.5

### Startup anchor recovery (2026-10-20)

On Zen `1.23.3b` / Gecko `158.0`, the normal browser reproduced the startup
failure twice: the external New Tab button started at `338px`, while its
correct slot began at `458px`. The pinned section occupied `336–456px`; the
ordinary section began at `496px`. The error was exactly the pinned section's
`120px` height, despite Zen reporting startup complete and the button naming
the correct ordinary-section anchor.

Updating Better Zen Folders reloaded Sine's styles and corrected the position,
but another restart reproduced the failure with Better Zen Folders `0.3.24`.
Resetting the anchor name did not correct it. A temporary, window-local user
rule that removed and reconstructed only the button's frame changed its top
from `338px` to `458px`, without reloading Sine or changing the tab layout.
The live evidence establishes stale anchor geometry and a successful frame
reconstruction workaround; it does not identify a particular Gecko source bug
or prove that every startup/mod combination is affected.

The runtime now waits for Zen's startup promise (or the workspace startup
promise on older Zen), lets two animation frames settle, and compares the
button with the current ordinary-section boundary. Only an error greater than
one CSS pixel triggers a synchronous frame reconstruction through a temporary
mod-owned attribute. The attribute is removed in `finally`. The runtime skips
disabled sticky/top/vertical settings, hidden or focused buttons, and cancels
pending startup work on unload. It does not reload other mods, move the button
in the DOM, write preferences or save a geometry offset.

### Verification

- `python -m unittest discover -s tests -v`: 13 tests pass.
- `node --test tests/runtime.test.mjs`: 14 tests pass. The new recovery cases
  first failed against v1.0.4, then passed with the repair. They cover native
  readiness, older-Zen fallback, alignment tolerance, preference gates, hidden/
  focused controls and unload before readiness or paint.
- In an isolated Sine profile on Zen `1.23.3b` / Gecko `158.0`, the final source
  passed the native test in `tests/native/startup-anchor.js`: the temporary rule
  computed a real zero-height button frame, the attribute was cleaned up,
  final placement error was zero, and all 51 tab identities, three folder
  states and checked preferences were preserved. Both runtime owners remained
  present, with no duplicate sizing style.
- That native test injects a measured-boundary error to exercise recovery
  deterministically. Natural cold starts in the isolated profile were already
  aligned; the natural startup failure was captured in the normal profile.
  These are separate evidence sources.
- No hover, pressed, focus, command or animation declarations changed.
- JavaScript syntax and Git whitespace checks pass.

Publishing is separate from receiving the update through Sine. The final
candidate has not been persistently installed or restarted in the normal
profile by this test. Confirm the next ordinary restart after updating to
`1.0.5`; the current-window frame-reconstruction recovery was verified live.
The top-placement requirement and the limitations below remain applicable.

## Previous candidate: version 1.0.4

### Tall pinned-folder repair (2026-09-27)

Tested environment: Zen `1.22.3b`, Gecko `156.0.1`, Sine `2.3.4.1c`.
The original sticky-top layout could shrink the ordinary-tab viewport to zero
when pinned folders were tall. SuperPins 1.7.2's stay-at-top feature reproduced
the same failure independently; this release changes only this mod.

The pinned section now keeps its natural flex basis but can shrink and scroll.
The ordinary section reserves two native row pitches (80 CSS pixels in the
tested density). A preference-gated author-origin style allows Gecko's shadow
`items-wrapper` to shrink. The equivalent user-origin rule did not work in the
tested engine. The runtime also restores selected/focused-tab reveal and pinned
drag-edge scrolling without replacing native selection or drop handlers.
Its reference-counted `__zenSectionScrollRepair` owner protocol permits a
separately repaired mod to share one set of listeners.

### Retained native-browser evidence

The following results come from the pre-publication investigation, not from the
Node fixture tests. The integrated runtime and CSS extension match that accepted
candidate after line-ending normalization; the preserved upstream CSS prefix
remains independently hash-checked.

| Check | Result and boundary |
| --- | --- |
| Layout matrix | 24/24 cases passed: each repaired mod alone and both load orders, three requested window heights, expanded/collapsed sidebars, reachable section endpoints and stable button position. |
| Sine lifecycle | Disable/re-enable, repeated rebuild, preference gates and workspace switching passed. No styles/owners remained after both modules unloaded. |
| Cold start in disposable profile | Both registered modules loaded automatically and the shadow slot could shrink. This was not a restart of a permanently patched everyday profile. |
| Visible pointer and keyboard checks | 6/6 passed: independent wheel scrolling, both native New Tab action modes, press scale 0.95, plus rotation 90 degrees and keyboard reveal. |
| Native long press | Opened Zen's container menu. |
| Manual reorder | User gestures produced four trusted drop events, changed ordering and preserved the synthetic fixture tabs. The automated drag/drop harness delivered no drops even in the no-mod control; it is not counted as passing. |
| Normal-profile temporary trial | Ordinary viewport changed from 0 to 80 CSS pixels. Tab identities, folder states and checked preferences were preserved. The user confirmed that the original problem was fixed and behavior correct. This trial applied both repairs in memory; no permanent profile installation is claimed. |

The earlier headless runs needed a content-sandbox override confined to the
owned disposable launch. Later visible desktop tests and the normal-profile
memory trial supplied separate evidence; headless results alone are not normal
browser acceptance. Raw captures, profile metadata, tab identifiers and local
paths remain private and are not part of the public package.

### Release checks and remaining limits

- 13 Python contract tests pass, including upstream preservation, current
  hover/pressed tokens, animations and Sine script registration. The changed
  layout and registration checks first failed against the previous package.
- 9 Node runtime tests pass: repeated load/unload, window-unload fallback,
  preference gating, selection/focus reveal, inactive/disconnected targets,
  drag-edge scrolling/cancellation and shared-owner unload order. These use
  browser API fixtures, not a Gecko rendering engine.
- JavaScript syntax and Git whitespace checks pass.
- No preference schema changes, native-method patches, mutation observers,
  extra Essentials sizing or network access were added.
- Top placement is still required. Bottom placement remains unsupported.
- With 12 Essentials and a requested height of 400 px (495 px actual content
  height), the pinned viewport could still collapse and the button clip.
  This adverse case remains unresolved and is outside the accepted practical
  window-size condition. The abandoned Essentials-sizing experiment is excluded.
- Updating only this mod cannot repair unmodified SuperPins 1.7.2's independent
  stay-at-top defect. The combined passing cases used both repaired candidates.
- Publishing this package does not install it into any running browser profile.

## Previous candidate: version 1.0.3

Version `1.0.3` restores the sticky button's native hover and pressed backgrounds
on Zen `1.22b` (Firefox `155.0.1`, build `20260904060728`). It uses
`--toolbarbutton-background-color-hover` and
`--toolbarbutton-background-color-active`, with the previous variable names as
fallbacks. No layout or animation declarations were changed.

On 2026-09-06, the previous rules reproduced fully transparent backgrounds
during actual WebDriver pointer hover and press in a disposable headless Zen
profile. With the candidate stylesheet registered as a user stylesheet, the
background matched Zen's native color values in light and dark color schemes,
with both expanded and collapsed sidebar attributes. Native opacity was 7% on
hover and 10% while pressed. Resting appearance remained transparent; press
scale was 0.95 and plus rotation was 90 degrees, resetting to 1 and 0 degrees
on release.

The legacy fallback also passed with the new tokens unset and only the old
tokens supplied in the current engine (an emulation, not an old-version browser
test). Disabling the plus-animation preference kept rotation at zero while the
press scale and both highlights continued to work. All 12 static tests passed.
Candidate CSS SHA-256:
`53BD14007CA690CDDD531DD89B941F4C92A819934A014D0EB6C7870652C89080`.

This is an engine-level interaction check, not a new Sine installation test or
a visual check in the user's profile. The top-placement requirement and known
bottom-placement limitation below continue to apply. The earlier release's
CSS hashes below describe that release, not this candidate.

## Previous decision: version 1.0.2

Version `1.0.2` corrects the Zen `1.21.15b` top-placement layout regression.
Sticky mode is qualified only with Zen's **Move New Tab button to top** setting
enabled. The exact candidate was loaded through the Sine mod directory of a
disposable profile cloned from the real Sine setup; the real profile was not
modified.

### Bound candidate

- Zen Browser: `1.21.15b`, Firefox `154.0`, build `20260818101929`
- Sine engine: `2.3.3.0`
- Mod version: `1.0.2`
- Candidate CSS SHA-256:
  `53D5D276564E58C4F812E77ABC2B09D880419266E0BCBE8D0A76E9AA33C13684`
- Pinned upstream commit:
  `f1a23de04c7a63d14647b9626756ad58184bff19`
- Profile: disposable clone of the real profile

### Regression and correction

Zen's Firefox 154 sync renamed `--tab-block-margin` to
`--tab-margin-block`. Version `1.0.1` used the removed name in the top-slot
reservation. An unresolved custom property invalidated the entire declaration,
so the reserved margin computed to `0px` while the anchored button remained
visible. The button therefore painted over Zen's current-space row.

Version `1.0.2` defines mod-owned height and margin values. The margin prefers
the current token, accepts the previous token, and falls back to `2px`; height
prefers Firefox's native `--tab-min-height` and falls back to `36px`. A missing
upstream spacing token can therefore no longer invalidate the reservation.

A later geometry-focused check found that bottom placement is not usable: the
last ordinary tab and the New Tab row overlap. The button measured
`857.5–893.5px` while the last tab measured `855.5–895.5px`. This was reproduced
through Sine in a clean profile and independently confirmed in a normal browser
profile. The earlier hit-target check did not detect this layout collision.

### Static verification

`python -m unittest discover -s tests -v`: **12 tests passed**.

The new regression checks fail if the slot returns to a single unguarded Zen
spacing token or if the external button loses its minimal stacking level.

### Live verification

With 40 overflow tabs, the corrected top placement measured:

| Sidebar | Button top at start/middle/end | Button hit target | Ordinary tab width, sticky off/on |
|---|---|---|---|
| Expanded | `126.5 / 126.5 / 126.5` px | Pass | `181 / 181` px |
| Collapsed | `158.5 / 158.5 / 158.5` px | Pass | `49.333 / 49.333` px |

The current-space row ended at `124.5px`; the button occupied
`126.5–162.5px`; and the first ordinary tab began at `164.5px`. The corrected
normal-tab section reserved `40px`, compared with `0px` under the removed
variable.

A real pointer hold produced button scale `0.95` and plus rotation `90deg`;
release restored scale `1` and rotation `0deg`.

A separate README media run used 38 generic overflow tabs with top placement.
Across seven scroll samples spanning a `771px` range, the button's top edge was
`148.5px` at every sample. The captured pointer hold measured scale `0.95` and
plus rotation `90deg`; release restored scale `1` and rotation `0deg`.

### Source durability assessment

- Zen's current `dev` source uses `--tab-margin-block` in its own vertical-tab
  geometry.
- The Firefox 154 sync commit changed both Firefox's New Tab margin and Zen's
  consumers from `--tab-block-margin` to `--tab-margin-block`, confirming the
  regression was an upstream rename rather than a guessed diagnosis.
- Current Zen workspace markup comments that
  `#tabbrowser-arrowscrollbox-periphery` remains an ID for Firefox
  compatibility, and Zen code still exposes `#tabs-newtab-button`,
  `#vertical-tabs-newtab-button`, and `zen.view.show-newtab-button-top`.

This is reasonably resilient to spacing-token churn, but userChrome/Sine mods
still depend on undocumented browser chrome and cannot be guaranteed across a
future structural DOM rewrite.

### Normal-profile confirmation

The isolated browser confirms top-placement geometry, hit testing, and
animation. The mod's top-placement behavior and New Tab function were
subsequently confirmed in the normal browser profile. Bottom placement remains
unsupported because of the reproduced overlap above.

## Previous 1.0.1 decision (superseded)

Version `1.0.1` is a candidate for headed user confirmation. Its layout,
hit-target, scrolling, workspace-switching, transparency, and press animations
passed in an isolated clone of the real Sine profile. Opening a tab remains an
interactive confirmation because the isolated browser's New Tab command
controller was unavailable.

Detailed raw browser-automation receipts are intentionally excluded from the
public repository because they contain machine-specific runtime metadata. This
document retains the claim-level results needed to understand the release
without publishing local paths, profile identifiers, or session state.

## Bound candidate

- Zen Browser: `1.21.9b`, build `20260725024203`
- Sine engine: `2.3.3.0`
- Mod version: `1.0.1`
- Candidate CSS SHA-256:
  `ABA020E197935544D5444E9B92F8CA45667B0A6086D7112797EE961D816A979D`
- Installed Sine CSS SHA-256:
  `ABA020E197935544D5444E9B92F8CA45667B0A6086D7112797EE961D816A979D`
- Pinned upstream commit:
  `f1a23de04c7a63d14647b9626756ad58184bff19`
- Upstream CSS-prefix SHA-256:
  `1c1908174deb5ead45597e9d14f438d56014fe32ef3d3f01beb2ba1cfb244e73`
- Profile: disposable clone of the real profile; the real profile was not
  modified

## Root cause and correction

Version `1.0.0` hid the scrolling `#tabs-newtab-button` and revealed Zen's
native external `#vertical-tabs-newtab-button`. For top placement it applied
`order: -1`, which moved that external button to the start of
`#zen-tabs-wrapper`. Zen's absolutely positioned Essentials region then painted
over it. The visible blank space was the replacement button's flow allocation,
while the button itself was underneath Essentials.

Version `1.0.1` keeps the external button in the original visual slot: after
the pinned section and immediately before ordinary tabs. It reserves one native
tab-height slot, anchors the external control to the active ordinary-tab
section, and makes ordinary tabs own vertical scrolling during sticky top
placement. The latter is necessary because native Zen otherwise scrolls the
anchor itself; it also means pinned tabs remain fixed while sticky top placement
is enabled. Sticky bottom placement keeps the existing external flex layout.

The resting surface remains transparent. No literal theme color, fixed
positioning, `z-index`, or guessed sidebar dimension was added.

## Static verification

Command:

```powershell
python -m unittest discover -s tests -v
```

Result: **11 tests passed**.

The suite binds all upstream CSS bytes and seven upstream preferences, validates
the metadata and sticky preference, rejects the failed `order: -1` rule, and
requires the active-workspace anchor, native collapsed width, isolated normal
tab scroller, transparent native surfaces, and both animations.

## Live verification

The exact repository CSS was copied into the cloned profile's installed Sine
mod directory. Both files produced the same SHA-256 shown above. Zen was then
restarted before measurement.

| Sidebar | Placement | Measured edge at start/middle/end | Hit target | First/last tab |
|---|---|---|---|---|
| Expanded | Top | `370 / 370 / 370` px top | Button | Reachable |
| Collapsed | Top | `598 / 598 / 598` px top | Button | Reachable |
| Expanded | Bottom | `1039 / 1039 / 1039` px bottom | Button | Reachable* |
| Collapsed | Bottom | `843.8 / 843.8 / 843.8` px bottom | Button | Reachable* |

\* These historical bottom checks measured edge stability and the hit target,
but did not test whether the final ordinary tab occupied the same row. The
later overlap measurement invalidates bottom-placement support.

The top matrix also passed with the SuperPins `stay-at-top` feature disabled,
which restored Zen's native workspace scroller before this mod isolated the
ordinary-tab scroller. In both states the measured drift was `0` px.

A real workspace-button click switched to another workspace with no pinned tabs
and 68 ordinary tabs. The anchor followed the newly active workspace; the
button remained the top hit target and stayed at `558` px through the current
`2475` px scroll range.

The expanded button kept its native `287 × 36` px geometry. The collapsed
button kept Zen's native `48 × 36` px geometry. The control retained:

- command: `cmd_newNavigatorTab`
- tooltip: `dynamic-shortcut-tooltip`
- label: `New Tab`
- transparent resting background

## Animation verification

A real WebDriver mouse pointer was moved onto the corrected collapsed/top
button and held down. After the transitions settled:

- `:active` was true;
- button scale was `0.95`;
- plus rotation was `90` degrees;
- release restored scale `1` and rotation `0`.

This verifies the actual pointer state and animations at the corrected button
location, rather than only matching CSS text.

## Remaining headed-user gate

The isolated process displayed a crashed content tab and had no controller for
`cmd_newNavigatorTab`; pointer release therefore could not prove tab creation.
Before treating `1.0.1` as qualified, confirm in the normal headed browser:

1. The button is visible in the same slot shown when sticky mode is disabled.
2. One click opens exactly one tab and both enabled animations play.
3. Hover, pressed, focus, and tooltip behavior remain native.
4. Top placement works after a normal Zen restart. Bottom placement is
   unsupported because ordinary tabs can overlap the New Tab row.

No universal compatibility claim is made.
