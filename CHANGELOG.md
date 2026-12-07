# Changelog

Newest first. Test details for each version are in
[VERIFICATION.md](VERIFICATION.md). The notes for 1.0.4 to 1.0.6 were moved here
unchanged from the README in December 2026.

## 1.0.7 (2026-12-07)

- New setting **Use Zen's Narrower, Rounder Highlight on the New Tab Button**
  (off by default). Off keeps the wide, squarer highlight. On lines the
  highlight up with the tab highlights below it and rounds it like Zen's own
  button. **Customise How Round the New Tab Button Is** still wins when it is on.
- With the button kept visible, an empty or invalid New Tab roundness size now gives
  the advertised 8px instead of square corners.
- Setting labels in Title Case. Their meaning and stored settings are unchanged.
- This fork's own changes are now under the Mozilla Public License 2.0 (see
  [LICENSE](LICENSE)); the original author's code is not covered by it.
  [NOTICE](NOTICE) and a note in the stylesheet say which parts are which.
- `theme.json` now names the original author, the settings file, the update
  time, `createdAt` and `fork`, which Sine's store reads.

## 1.0.6 (2026-11-13)

Version `1.0.6` makes dragging tabs upward scroll the ordinary tab list. Holding
dragged tabs in the top 48 pixels of the list, or over the New Tab row just
above it, scrolls the list up (faster nearer the edge); the bottom strip scrolls
down. Before, the pointer reached the pinned/folder area and the list stayed
still. Dropping is still Zen's own. SuperPins `1.7.4` ships the same shared
code, and whichever newer copy loads takes over an older one, so updating
either mod first is fine.

## 1.0.5 (2026-10-20)

Version `1.0.5` adds recovery for the New Tab button starting above restored
folders. After Zen's startup completes, it checks the actual tab-section
boundary and reconstructs only the button's layout if it is more than one CSS
pixel out of place. It leaves an aligned button or a focused button alone.
The repair was exercised in Zen `1.23.3b` (Gecko `158.0`) through Sine. See the
verification record for the observed live failure, recovery and test limits.

## 1.0.4 (2026-09-27)

Version `1.0.4` repairs ordinary tabs becoming unreachable below tall expanded
pinned folders. The repair was tested on Zen `1.22.3b` (Gecko `156.0.1`) with
Sine `2.3.4.1c`, including expanded/collapsed sidebars, native New Tab actions,
press/plus animations, independent scrolling, keyboard reveal and Sine unload/
reload. A temporary trial in a normal browser window was also confirmed to fix
the original problem. That trial was memory-only, not a persistent installation.

## 1.0.3 (2026-09-06)

Restores the sticky button's hover and pressed highlights on Zen `1.22b`, where
they had become fully transparent. It uses the current toolbar-button colour
variables, with the previous names as fallbacks.

## 1.0.2 (2026-08-23, first published version)

Fixes the button covering Zen's current-space row on Zen `1.21.15b`, caused by
Zen renaming the `--tab-block-margin` spacing variable. Bottom placement was
found to overlap the last tab and is unsupported.

Versions `1.0.0` and `1.0.1` were unpublished development candidates: `1.0.0`
let Essentials paint over the button; `1.0.1` kept the button in its native
slot above the ordinary tabs.
