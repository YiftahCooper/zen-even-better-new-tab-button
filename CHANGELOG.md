# Changelog

Newest first. Test details for each version are in
[VERIFICATION.md](VERIFICATION.md). The notes for 1.0.4 to 1.0.6 were moved here
unchanged from the README in December 2026.

## 1.0.16 (2026-12-13)

- The settings window is narrower. It groups button and corner settings
  under clearer headings and stacks controls below their names when space
  is tight. The first switch explains how to get Paste & Search back.

## 1.0.15 (2026-12-13)

- Ctrl+Tab brings the selected tab into view even in a closed parent folder.
- When a tab closes, the list scrolls smoothly back to a distant pin. This
  respects Reduced Motion.

## 1.0.14 (2026-12-13)

- The scrolling + now shows Zen's Paste & Search label and clipboard preview
  beside the icon. With the sidebar collapsed, only the icon appears.

## 1.0.13 (2026-12-12)

- Collapsed sidebar icons stay centered. Tab highlights no longer widen the
  list or add a horizontal scrollbar.

## 1.0.12 (2026-12-12)

- Turning off the New Tab button in Zen now hides it in both positions.
- A long list of Essentials can scroll in a short window, leaving room for
  the +, pinned folders and ordinary tabs.
- Pinning, unpinning or moving the current tab into or out of Essentials
  brings it into view in the new list.
- The preview in settings now matches the collapsed sidebar. Folder names
  stay clear of the icon in right-to-left layouts.

## 1.0.11 (2026-12-12)

- In right-to-left layouts, the + stays centred and clickable with the
  sidebar collapsed. Reduced Motion turns off the spin and shrink effects.
- Clicking near either end of the + button now works even if you hold the
  mouse down through the press animation. This also applies when the button
  scrolls with the tabs.
- With the + kept in view above the tabs, a blank tab that has scrolled out
  of sight comes back into view if Zen reuses it for the address you enter.
- When closing a tab takes you back to a distant folder tab, the list
  scrolls smoothly. Reduced Motion keeps the change immediate.
- **Fully Rounded** and large custom tab corners no longer cut off the first
  and last tabs in a folder.

## 1.0.10 (2026-12-12)

- When you keep the + at the bottom, the last tab now stops above it. The
  tab label and the + used to overlap, making both hard to see.

## 1.0.9 (2026-12-08)

- The + button's highlight now takes its corners from **Tab Corners**, always: make
  your tabs rounder or squarer and the highlight follows, with nothing else to set.
  This works with the button kept in view and in its normal place.
- **New Tab Button Highlight** now only picks the width: **Wide (Default)** or **As
  Wide as Tabs**. It is hidden while **Keep the New Tab Button in View** is off,
  because the button then keeps Zen's own width. **New Tab Button Corner Size** is
  gone.
- Your choice moves over once, at startup: **Tab Width, Zen's Corners** and **Tab
  Width, Custom Corners** become **As Wide as Tabs**; **Wide, Custom Corners** becomes
  **Wide**. The size you typed stays saved but is no longer used.
- What looks different afterwards, measured in a test Zen: the highlight's corners,
  wherever they were not already your tabs' corners. With the default settings
  (Wide, Zen's Default tabs) the highlight's corners go from 8px to 14px, Zen's tab
  corners. The width never changes. Nothing else changes.
- The settings preview and the description of **Tab Corners** say that the highlight
  follows the tabs.
- Without Sine's JavaScript setting (so nothing is moved), the older choices keep
  their width: 1.0.8's **Tab Width** choices and 1.0.7's Zen-style highlight stay as
  wide as the tabs. The highlight's corners follow the tabs there too, including tabs
  still rounded by 1.0.7's checkbox and size.
- The highlight uses the same corner setting as the tabs. With a % size in **Custom
  Size**, or a size larger than a shape allows, its curve can differ slightly, because
  the highlight and the tabs differ a little in size (measured: `40% / 8px` gives the
  tab a 104.8px curve and the Wide highlight 108.8px). Matching it exactly would need a
  script watching every change of tab size, and it would still differ without Sine's
  JavaScript.
- Known limit without Sine's JavaScript: a profile that still has 1.0.7's Zen-style
  highlight switched on and later chose **Wide** gets a highlight as wide as the tabs
  (Sine stores the same value for a chosen Wide as for its default, so the stylesheet
  can't tell them apart). Fix: set `btrnewtab.zen-hover` to `false` in `about:config`.

## 1.0.8 (2026-12-08)

- One control for each thing. **Tab Corners** and **Folder Corners** are dropdowns
  (Zen's Default, Square, Slightly Rounded, Rounded, Fully Rounded, Custom Size) in
  place of a checkbox and a size box each. **New Tab Button Highlight** (Wide, Tab Width,
  Zen's Corners, Wide, Custom Corners, Tab Width, Custom Corners) replaces the New Tab
  roundness checkbox, its size box and the Zen-style highlight checkbox, which all set
  the button's corners.
- **Tab Width, Zen's Corners** is 1.0.7's Zen-style highlight. With the button not
  kept in view, only the two Custom Corners choices change it (that button already
  has Zen's width and corners). To match tabs you made rounder or squarer, pick **Tab
  Width, Custom Corners** and type the same size.
- A size box now shows only when its dropdown uses it. Sine shows every
  conditional setting when its settings first open (it checks the condition before the
  row is on the page); a small script on the settings page applies the condition.
- A live preview at the top of the settings: the + button, the selected tab and a
  folder (with Zen's own folder icon), copied from your sidebar at real size and in your Zen colours, redrawn as
  you change a setting.
- Settings have descriptions and two groups, New Tab Button and Tabs and Folders.
  Labels: **Keep the New Tab Button in View**, **Turn the Plus When Clicked**.
- Your settings move over once, at startup, and every 1.0.7 combination looks the same
  afterwards: a custom size of 0, 4 or 8px becomes that named choice, any other size
  becomes Custom with your size kept. Your own button corners become **Wide, Custom
  Corners**, or **Tab Width, Custom Corners** with the Zen-style highlight also on. The
  Zen-style highlight alone becomes **Tab Width, Zen's Corners**. No size box is
  changed, so a size you typed but had switched off is still there when you use it.
  Your old choices win over the defaults Sine writes when it builds its settings page,
  which can happen first; the old checkboxes are cleared only after they have been
  carried over. If Sine's settings are open while this happens (as when you update the
  mod from them), they show the new choices at once. Every size draws as before,
  including several values (`4px / 12px`) and blank, invalid or keyword sizes.
- README reorganised: features first, Install at the end.
- The original author's stylesheet is unchanged. Its rules keyed to the old
  checkboxes stay in the file and are idle once those are cleared. Without Sine's
  JavaScript setting nothing is moved; old roundness settings keep working from
  `about:config`.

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
