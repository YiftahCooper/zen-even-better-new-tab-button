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
with `-moz-pref(name, value)`) replace them. Upstream's three `*.border-radius`
string prefs stay as the Custom size boxes, shown only for `custom` (and, for the
button, `tabs-custom`). `migrateSettings()` in `newtab-layout.uc.mjs` moves old values
once and clears the old checkboxes, which leaves upstream's rules that key on them
idle. The old checkboxes decide: Sine writes each dropdown's default when it builds
its settings page, possibly before the first run, so a dropdown holding its default
is overwritten; one holding anything else was set by the user and is kept. Each of
the four 1.0.7 button combinations has a `btrnewtab.highlight` value whose rules are
1.0.7's (`tabs` is `zen-hover`'s rule word for word, and does nothing when the
button is not kept in view), so the migration never writes a size pref: dormant
sizes survive, and Sine's size variables, built before mod scripts run, stay
current without a refresh, however often the script loads. The upstream CSS is
untouched; the new rules live in the extension.

The small JavaScript module supplies a Gecko shadow-slot sizing rule and
keyboard/drag-edge scrolling support. Its behavior is enabled only for vertical
tabs with sticky mode and top placement enabled. Apart from the one-time settings
migration it does not write preferences, and it does not create or move tabs,
replace native tab methods, or make network requests.

`settings-preview.uc.js` runs only on Sine's settings page (`about:preferences`,
`about:settings`). It draws the preview by measuring the most recent browser
window's sidebar (the visible New Tab button, the selected tab's `.tab-background`,
a folder's label box and its `::before` corners, the hover colour through a probe
element, and `#zen-browser-background::after` for the background), and hides each
size box unless its dropdown is `custom`. Sine (upstream `main`, December 2026)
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
touches another Zen profile. It also has three checks that print PASS or FAIL:
`corners` (every corner and highlight choice against the real sidebar, kept in view
and not), `preview` (the settings preview against the real sidebar in five setting
combinations, its colours in light and dark, and the size boxes' visibility) and
`migration` (run on its own; starts Zen with 1.0.7 settings and the dropdown defaults
Sine writes, as if its page had been built first). `tools/upgrade_check.py` runs Zen
with 1.0.7 (from `main`) and then this checkout for 28 combinations of old settings,
building Sine's settings page before each migration and leaving it open while the
script loads twice in a row, and checks that the button, a tab and a folder measure
the same in both and that the open page shows the migrated choices.

Sine sets the value a dropdown shows only when it builds the settings page, so
`migrateSettings()` also sets the `label` and `value` of the matching `menulist` in
any open settings page (found through `Services.wm`, by Sine's row id: the pref name
with dashes), and its `selectedItem` (Sine sets the attributes before attaching the
menu, which is when a menulist picks its item; an attached one keeps its item),
synchronously, before a second load could run. The button in its
normal place takes the size straight into `border-radius`, as 1.0.7 did there; the
registered `--btrnewtab-checked-radius` (`<length-percentage>+`, which rejects the
slash syntax, and falls back to 8px) is only used for the kept-in-view button, also as
in 1.0.7. So a blank or invalid button size gives 8px kept in view and square corners
in the normal place, as in 1.0.7, and the size box's description says so. The Custom
tab and folder corners pass the size on with no fallback (`var(--btrtabs-border-radius)`),
because 1.0.7 used it directly: a fallback would turn `inherit` (and an unset
variable) into 8px where 1.0.7 drew square corners.

## Release checklist

Bump `version` and set `updatedAt` (current UTC time, later than the published
one: Sine updates only when it is newer) in `theme.json`, update the version line
in the README, add a `CHANGELOG.md` entry and a `VERIFICATION.md` record, and run
both test suites. Keep the upstream CSS unchanged (the tests check this).
