# Even Better New Tab Button

Keeps Zen's New Tab (**+**) button in view while you scroll a long list of tabs, and
lets you choose how round your tabs and folders are. The button's highlight follows your tabs.

<p align="center">
  <img src="assets/sticky-demo.gif" width="280" alt="Zen's sidebar with three pinned tabs and a long list of ordinary tabs. The ordinary tabs scroll down and back up while the + button above them stays in place. Then the pointer rests on the + button, which gets a grey highlight, and presses it, which makes it shrink a little.">
</p>
<p align="center"><em>The + button stays put while the tabs below it scroll.</em></p>

*Version 1.0.15. A mod for [Zen Browser](https://zen-browser.app/), maintained by
YiftahCooper as a fork of
[Better New Tab button](https://github.com/themaster5209/zen-better-new-tab-button)
by themaster5209, whose look, animations and roundness options it keeps.*

## Features

### The + button stays in view

By default, Zen puts the + below your pinned tabs and folders. It usually scrolls
away with the ordinary tabs. Here’s how the mod changes that layout.

- The + stays just above your ordinary tabs while you scroll through them.
- Pinned tabs and folders stay above the button. When they get very tall, they
  scroll in their own area, so at least two ordinary tabs stay in view.
- If your Essentials (favourite sites) would crowd out the tabs, scroll over
  their icons to see the rest. This also works with the sidebar collapsed.
- When you change tabs with the keyboard, the list scrolls to show the tab you
  picked, even inside a closed folder.
- If you pin the current tab or move it into or out of Essentials, its new
  position comes into view.
- If closing a tab brings you back to a pin or folder tab out of sight, the
  list scrolls smoothly to it unless you use Reduced Motion.
- Zen may reuse a blank tab when you enter an address. If that tab has scrolled
  out of sight, the mod brings it back into view.
- When you drag a tab to the top or bottom edge of the list, the list scrolls.
  Holding the tab over the + button also scrolls up.
- It works with the sidebar open or collapsed, and the button works as before:
  click, tooltip, keyboard focus, and Zen's hover and click colours.

<p align="center">
  <img src="assets/tall-pinned.png" width="280" alt="An open pinned folder called Reading fills most of the sidebar and has its own scroll bar. Below it are the + button and two ordinary tabs.">
  &nbsp;&nbsp;
  <img src="assets/collapsed-sidebar.png" width="60" alt="The collapsed Zen sidebar: three pinned tab icons, a line, the + button, then a column of ordinary tab icons">
</p>
<p align="center"><em>Left: a tall pinned folder scrolls on its own, and two ordinary tabs stay visible below the + button. Right: the collapsed sidebar.</em></p>

In Zen's settings, turn on **Show the new tab button in the tab list**.
Turning it off hides the + even when this mod is on.
Leave **Keep the new tab button above the tabs** on for the layout shown
above. Turn it off if you prefer the + at the bottom of the sidebar. In that
position the tab list scrolls above the button.

![Zen's settings with "Keep the new tab button above the tabs" turned on](assets/zen-setting-top.png)

To let the button scroll with the tabs again, turn off **Keep the New Tab Button
in View** in the mod settings.

### The button's highlight

The grey shape behind the + when you point at it. Its corners are always the same as
your tabs' corners, so when you make your tabs rounder or squarer with **Tab Corners**,
the highlight follows. There is nothing else to set.

**New Tab Button Highlight** picks its width while the button is kept in view:

- **Wide** (the default): reaches a little further out than the tab highlights.
- **As Wide as Tabs:** lines up exactly with the tab highlights below it.

With **Keep the New Tab Button in View** off, the button keeps Zen's own width, so
this setting is hidden; the corners still follow your tabs.

![Two copies of the same sidebar with the pointer on the + button. Left: Wide, a grey highlight that reaches further out than the tabs below it. Right: As Wide as Tabs, a highlight exactly as wide as the tab highlights below it. Both have the same rounded corners as the tabs.](assets/hover-highlight.png)

*Left: **Wide**. Right: **As Wide as Tabs**.*

The + and its highlight shrink a little when you press the button. The whole
button stays clickable, right up to its edges. **Turn the Plus When Clicked**
(on by default) also turns the + a quarter turn. Reduced Motion turns off
both effects. The button shows only the +, without the words "New Tab".

### Tab and folder corners

**Tab Corners** and **Folder Corners** choose how round your tabs and folder rows are:
**Zen's Default**, **Square**, **Slightly Rounded (4 px)**, **Rounded (8 px)**,
**Fully Rounded** (round ends) or **Custom Size**, which shows a box for any size
(for example `6px`). The + button's highlight uses the same corner setting as your
tabs. With a size in % (such as `40%`), or a size larger than a shape allows, its
curve can differ slightly from the tabs', because the highlight and the tabs differ a
little in size.
Essentials (Zen's grid of favourite sites at the top) keep Zen's look. Any choice but Zen's default for folders also moves the folder icon and name
slightly inwards.

![Two copies of the same sidebar, with the pointer on the + button. Left: Tab Corners set to Square, so the selected tab and the + highlight both have square corners. Right: Tab Corners set to Fully Rounded, so both have round ends.](assets/roundness.png)

*Left: **Tab Corners** set to **Square**. Right: **Fully Rounded**. The + highlight
follows the tabs in both.*

### A live preview in the settings

At the top of the mod's settings, a preview shows the + button, a tab and a
folder if you have one. It uses your sidebar's colours and updates as you
change a setting. Collapse the sidebar and the preview shows just the icons.

## Settings

![The mod's settings: a preview of the + button, a tab and a folder; then the New Tab Button group with Keep the New Tab Button in View (ticked), New Tab Button Highlight (Wide (Default)) and Turn the Plus When Clicked (ticked); then the Tabs and Folders group with Tab Corners and Folder Corners, both on Zen's Default.](assets/mod-settings.png)

| Setting | Default | What it does |
| --- | --- | --- |
| *New Tab Button* | | |
| Keep the New Tab Button in View | On | Keeps the + in view above or below the tabs. [More](#the--button-stays-in-view) |
| New Tab Button Highlight | Wide | Wide or As Wide as Tabs. Its corners follow Tab Corners. Shown while the button is kept in view. [More](#the-buttons-highlight) |
| Turn the Plus When Clicked | On | The + turns a quarter turn while you hold the button down. |
| *Tabs and Folders* | | |
| Tab Corners | Zen's Default | How round tabs and the + highlight are. [More](#tab-and-folder-corners) |
| Tab Corner Size | 8px | Shown for Custom Size. |
| Folder Corners | Zen's Default | How round folder rows are. |
| Folder Corner Size | 8px | Shown for Custom Size. |

If you set custom roundness in version 1.0.7 or earlier, the mod moves it to these
choices the first time it starts. Since 1.0.9 the + highlight's corners follow your
tabs, so if you had given the button corners of its own, it now takes your tabs'
corners instead (see [CHANGELOG.md](CHANGELOG.md)).

## Limits and problems

- **Paste & Search.** In Zen 1.26, turn off **Keep the New Tab Button in View**
  to use this shortcut. Hold Ctrl (Command on Mac) over the scrolling + to
  preview the clipboard, then click to open an address or search. Release the
  key for a normal new tab. The fixed + has no Paste & Search shortcut.

- **SuperPins 1.7.2.** Its setting **Keep pinned tabs at the top when scrolling** can
  also make ordinary tabs disappear below tall pinned folders. Turn that setting off,
  or use SuperPins 1.7.4 or later from
  [YiftahCooper/Zen-Themes](https://github.com/YiftahCooper/Zen-Themes/tree/main/SuperPins).
- **Without Sine's JavaScript setting**, the corners and highlight still work, but
  keeping the button in view doesn't work properly (tall pinned folders can hide your
  ordinary tabs), so switch it off. The settings preview needs the script too. Older
  settings are then not moved, but they keep their look: the highlight keeps its
  width, and its corners follow the tabs. One exception: if 1.0.7's Zen-style
  highlight is still switched on there and you later chose **Wide**, the highlight
  stays as wide as the tabs; set `btrnewtab.zen-hover` to `false` in `about:config` to
  fix it. The script helps the tab areas scroll, fixes the
  button's position after Zen starts and draws the preview; it does not create or
  move tabs or connect to the internet.
- Tested on Zen 1.26b (December 2026) in fresh Linux profiles. Version 1.0.7 was
  also checked next to Better Zen Folders, Zen Icons and the Glance mods from
  [Zen-Mods](https://github.com/YiftahCooper/Zen-Mods), with the sidebar on the left
  and right, open and collapsed, light and dark, compact mode and a restart. Zen has
  no official way for mods to change its sidebar, so a Zen update can break this mod.

Version history is in [CHANGELOG.md](CHANGELOG.md), test records in
[VERIFICATION.md](VERIFICATION.md), and how the mod works in
[DEVELOPMENT.md](DEVELOPMENT.md).

## Credits and licence

A fork of
[Better New Tab button](https://github.com/themaster5209/zen-better-new-tab-button)
by **themaster5209** (Discord: `themaster_5209_`). Their stylesheet is kept here
unchanged. Thanks also to [CosmoCreeper](https://github.com/CosmoCreeper), who helped
develop the original, which has a
[thread in the Zen Discord server](https://discord.com/channels/1088172780480114748/1404796233591296081).
This fork adds keeping the button in view, the corner and highlight choices, the
settings preview and the JavaScript helper.

The original mod was published without a licence. Its code (the stylesheet before the
line `=== Even Better New Tab Button: sticky extension ===`, and the plus-animation
setting) belongs to themaster5209, and the licence below does not cover it. This fork's
own work is under the [Mozilla Public License 2.0](LICENSE).
[NOTICE](NOTICE) lists which file, and which part of a file, each applies to.

## Install

In [Sine](https://github.com/CosmoCreeper/Sine), turn on **Enable installing JS from
unofficial sources** (it applies to every mod you install from a GitHub link), install
from `https://github.com/YiftahCooper/zen-even-better-new-tab-button` and restart Zen.
The settings are behind the gear on the mod's card in Sine Mods; see
[Zen-Mods: Installation](https://github.com/YiftahCooper/Zen-Mods#installation) for more.
