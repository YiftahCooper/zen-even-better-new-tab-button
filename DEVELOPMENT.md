# Development notes

Technical detail for people changing or reviewing this mod. The user guide is
[README.md](README.md). Design notes are in [docs/superpowers](docs/superpowers).

## Upstream files

The CSS before the isolated extension is preserved byte-for-byte from upstream
commit `f1a23de04c7a63d14647b9626756ad58184bff19`. The first seven preferences keep
upstream's properties, types, defaults and conditions; since 1.0.7 their labels
are in Title Case (the owner's rule for all his mods). Upstream has no licence, so
its code is not relicensed; this fork's own additions are MPL-2.0 (see README).

The small JavaScript module supplies a Gecko shadow-slot sizing rule and
keyboard/drag-edge scrolling support. Its behavior is enabled only for vertical
tabs with sticky mode and top placement enabled. It does not write preferences,
create or move tabs, replace native tab methods, or make network requests. Sine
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
touches another Zen profile.

## Release checklist

Bump `version` and set `updatedAt` (current UTC time, later than the published
one: Sine updates only when it is newer) in `theme.json`, update the version line
in the README, add a `CHANGELOG.md` entry and a `VERIFICATION.md` record, and run
both test suites. Keep the upstream CSS and the first seven preferences' properties
unchanged (the tests check this).
