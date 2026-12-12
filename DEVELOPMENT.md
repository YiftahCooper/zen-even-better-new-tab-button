# Development notes

Technical detail for people changing or reviewing this mod. The user guide is
[README.md](README.md). Design notes are in [docs/superpowers](docs/superpowers).

## Upstream files

The CSS before the isolated extension is preserved byte-for-byte from upstream
commit `f1a23de04c7a63d14647b9626756ad58184bff19`. Upstream has no licence, so its
code is not relicensed; this fork's own additions are MPL-2.0 (see NOTICE).

Since 1.0.8 the settings window has one control per thing (the owner's rule of
8 December 2026). Upstream's `*.enable-border-radius` checkboxes and the 1.0.7
`btrnewtab.zen-hover` checkbox are gone from the window; `btrtabs.corners`,
`btrfolders.corners` and `btrnewtab.highlight` (string dropdowns, matched in CSS
with `-moz-pref(name, value)`) replace them. Upstream's `btrtabs.border-radius` and
`btrfolders.border-radius` string prefs stay as the Custom size boxes, shown only
for `custom`. `migrateSettings()` in `newtab-layout.uc.mjs` moves old values once and
clears the old checkboxes, which leaves upstream's rules that key on them idle. The
old checkboxes decide: Sine writes each dropdown's default when it builds its
settings page, possibly before the first run, so a dropdown holding its default is
overwritten; one holding anything else was set by the user and is kept. The
migration never writes a size pref, so dormant sizes survive and Sine's size
variables, built before mod scripts run, stay current without a refresh.

Since 1.0.9 (the owner, 8 December 2026: a user should not need to know a trick to
make the + highlight match rounded tabs) the button's corners always follow Tab
Corners: for Zen's Default the button gets `var(--border-radius-medium)` (what Zen's
`.tab-background` uses), and for every other choice the same `--btrntb-tab-radius`
the tabs get, on both `#vertical-tabs-newtab-button` (kept in view) and
`#tabs-newtab-button` (normal place). Both rules are skipped while upstream's
`btrnewtab.enable-border-radius` is still set, which only happens without Sine's
JavaScript, so that old setting keeps working there. `btrnewtab.highlight` is only
a width now (`wide`, `tabs`), conditioned on `btrnewtab.sticky`; the migration turns
1.0.8's `custom` into `wide` and `tabs-custom` into `tabs`, and 1.0.7's `zen-hover`
into `tabs`. `btrnewtab.border-radius` is no longer in the window or read by the
extension; a value the user typed stays in their prefs. `tools/highlight_compare.py`
photographs and measures the highlight for every 1.0.8 combination in 1.0.8 and in
this checkout. The upstream CSS is untouched; the new rules live in the extension.

In 1.0.10, when the + is at the bottom, the scrollbox above the button
becomes the containing block for Zen's absolutely positioned workspace. The
workspace now fills that width exactly because the scrollbox already includes
the sidebar padding. This also works when SuperPins places Essentials below
the tabs and already positions the scrollbox. Run
`tools/readme_screenshots.py bottom` to check the last row and the + together.

Since 1.0.11, the + icon and its `::after` highlight shrink on press while
the button keeps its full hit area. Zen already uses `::before` to extend
that area. Both buttons need overrides because Zen also scales them.
The radius on a split tab still follows Tab Corners. A folder uses the same
`.tab-group-container` class for its whole list, so its container stays square.
Run `tools/readme_screenshots.py press folder-edges` to check both interactions.
The press check also holds Ctrl over the scrolling button in Zen 1.26, checks
the label and clipboard preview, then releases Ctrl and tests an ordinary click.
Zen handles Paste & Search only on `#tabs-newtab-button`.

The layout helper runs while Zen shows the vertical button and the mod keeps it
in view. The top placement needs Gecko shadow-slot sizing and separate tab lists
with keyboard and drag scrolling. For either placement a resize observer measures
the actual tab area so a long grid of Essentials can scroll without hiding the
button. This works when SuperPins moves the grid below the tabs too.
Apart from the one-time settings
migration it does not write preferences, and it does not create or move tabs,
replace native tab methods, or make network requests.

`settings-preview.uc.js` runs only on Sine's settings page (`about:preferences`,
`about:settings`). It draws the preview by measuring the most recent browser
window's sidebar (the visible New Tab button, the selected tab's `.tab-background`,
a folder's label box and its `::before` corners, the hover colour through a probe
element, and `#zen-browser-background::after` for the background), and hides each
size box unless its dropdown is `custom` (and New Tab Button Highlight unless Keep
in View is on). Sine (upstream `main`, December 2026)
runs a row's condition check in `setupPrefObserver` before the row is appended, so
conditional rows show on first open until the controlling pref changes; this
script works around that. It writes no preferences, survives loading twice and is
removed on unload. Sine
unloading removes its style and releases its input listeners. CSS alone is not
the complete tall-folder repair; if the module cannot load, disable sticky mode.

## Tests

```powershell
python -m unittest discover -s tests -v
node --test tests/runtime.test.mjs
```

The tests bind the preserved upstream CSS and preferences, validate the mod
metadata and sticky preference, and constrain the extension to the selected Zen
controls. The Node tests execute the shipped runtime against browser API
fixtures to check preference gates, selection reveal, drag scrolling and unload
ownership. They do not simulate Gecko layout. Both suites complement rather
than replace live Zen and Sine testing.

## README pictures

`tools/readme_screenshots.py` regenerates the pictures in `assets/` in a disposable Zen
on a private virtual screen, with fictional local pages (see its docstring). It never
touches another Zen profile. Several checks print PASS or FAIL, including
`short-sidebar` (run on its own with 12 Essentials and a tall folder),
`corners` (every corner and highlight choice against the real sidebar, kept in view
and not: the button's corners equal the tab's for every Tab Corners choice),
`preview` (the settings preview against the real sidebar in seven setting
combinations, its colours in light and dark, and the conditional rows' visibility),
`migration` (run on its own; starts Zen with 1.0.7 settings and the dropdown defaults
Sine writes, as if its page had been built first) and `migration-108` (run on its
own; starts Zen with 1.0.8's Tab Width, Custom Corners), `no-js` (run on its own;
starts Zen with Sine's JavaScript off and 1.0.7 settings, then sets 1.0.7 and 1.0.8
values the script would have moved: the + keeps the old width and the tabs' corners)
and `percent` (a `40% / 8px` Custom Size: the drawn corner of the tab and the + in
pixels; As Wide as Tabs matches, Wide's curve is a little longer, as the README
says). `tools/highlight_compare.py`
runs Zen with 1.0.8 (from `main`) and then this checkout for 18 combinations of 1.0.8
settings and writes side-by-side pictures, light and dark. `tools/upgrade_check.py`
is the 1.0.7 to 1.0.8 record (see its docstring).

Sine sets the value a dropdown shows only when it builds the settings page, so
`migrateSettings()` also sets the `label` and `value` of the matching `menulist` in
any open settings page (found through `Services.wm`, by Sine's row id: the pref name
with dashes), and its `selectedItem` (Sine sets the attributes before attaching the
menu, which is when a menulist picks its item; an attached one keeps its item),
synchronously, before a second load could run. The Custom tab and folder corners
pass the size on with no fallback (`var(--btrtabs-border-radius)`), because 1.0.7
used it directly: a fallback would turn `inherit` (and an unset variable) into 8px
where 1.0.7 drew square corners. The + button uses the same variable, so it is
square exactly when the tabs are.

## Release checklist

Bump `version` and set `updatedAt` (current UTC time, later than the published
one: Sine updates only when it is newer) in `theme.json`, update the version line
in the README, add a `CHANGELOG.md` entry and a `VERIFICATION.md` record, and run
both test suites. Keep the upstream CSS unchanged (the tests check this).
