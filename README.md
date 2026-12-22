# Even Better New Tab Button

Keep the **+** (New Tab) button in reach as you scroll through a long list
of tabs in [Zen Browser](https://zen-browser.app/). Put it above the list
or at the bottom of the sidebar. You can also choose how round the tabs,
folders and button look.

<p align="center">
  <img src="assets/sticky-demo.gif" width="280" alt="The + stays below three pinned tabs while ordinary tabs scroll up and down. The button lights up when the pointer reaches it and shrinks slightly when pressed.">
</p>

*Version 1.0.16. YiftahCooper's fork of
[Better New Tab button](https://github.com/themaster5209/zen-better-new-tab-button)
by themaster5209.*

## Choose where the + goes

In Zen's own **Layout** settings, turn on **Show the new tab button in the tab
list**. Turning it off hides the + in either position.

![Zen's Layout settings with Show the new tab button in the tab list and Keep the new tab button above the tabs both on.](assets/zen-setting-top.png)

- Leave **Keep the new tab button above the tabs** on to put the + between
  your pinned tabs (tabs you keep at the top) and your ordinary tabs.
- Turn it off to keep the + at the bottom. Even the last tab scrolls clear
  of the button.

The [mod's own settings](#install) have a separate switch, **Keep the New
Tab Button in View**. It's on by default. Turn it off to let the + scroll
with the tabs.

### Paste & Search in Zen 1.26

If you use this shortcut, turn **Keep the New Tab Button in View** off.
Zen offers Paste & Search only on the scrolling button.

Copy an address or some text, then hold **Ctrl** (**Command** on a Mac)
over the +. Click to open the address or search for the text. To open an
ordinary new tab instead, release the key before clicking. The expanded
sidebar shows a preview of your clipboard. The collapsed sidebar (icons
only) shows just the clipboard icon.

## Find a tab in a long list

With the + fixed above the ordinary tabs, tall pinned folders scroll in
their own area. Open a folder with dozens of tabs and there's still room
for the + and two ordinary tabs below it.

<p align="center">
  <img src="assets/tall-pinned.png" width="280" alt="The Reading folder has its own scroll bar. The + and two ordinary tabs remain visible below it.">
  &nbsp;&nbsp;
  <img src="assets/collapsed-sidebar.png" width="60" alt="In the collapsed sidebar the + still separates pinned tabs from ordinary tabs.">
</p>

- Switch tabs with **Ctrl+Tab** and the list reveals the selected tab, even
  inside a closed folder. Close a tab and the list scrolls back to the pin
  or folder tab you return to.
- If Zen reuses a blank tab when you type an address, the list brings that
  tab back into view.
- Drag a tab to the top or bottom edge of the list to scroll. Hold it over
  the + to scroll up.

With the + fixed in either position, you can scroll over Essentials (Zen's
grid of favourite sites) when they fill a short window. This works with the
sidebar collapsed too. If you pin or unpin the current tab or move it into
or out of Essentials, its new position comes into view.

To hide the line and **Clear** button, open **Divider and Clear** in
[SuperPins](https://github.com/YiftahCooper/Zen-Themes/tree/main/SuperPins#hide-the-clear-button).
Set **Show Divider Above Unpinned Tabs** to **Never** and leave **Show It at
the Bottom Instead** off. To keep the line and hide just the button, turn
off **Show Clear on the Divider** instead.

## Change the button's highlight

Point at the + to see its highlight. **New Tab Button Highlight** sets
the width. **Wide** (the default) extends a little beyond the tabs.
**As Wide as Tabs** lines up with the tab highlights.

![Wide on the left extends past the tabs. As Wide as Tabs on the right lines up with them.](assets/hover-highlight.png)

If the + scrolls with the tabs, it keeps Zen's width and this setting hides.
In both layouts the corners follow **Tab Corners**.

Press the + and it shrinks slightly. The whole row stays clickable, including
both ends. **Turn the Plus When Clicked** is on by default and turns the +
a quarter turn while you hold it down. Reduced Motion turns off both effects
and makes the return to a distant tab immediate.

## Round the tabs and folders

**Tab Corners** and **Folder Corners** both start at **Zen's Default**.
Set them separately to **Square**, **Slightly Rounded (4 px)**, **Rounded
(8 px)**, **Fully Rounded** (round ends) or **Custom Size**.

![Square tabs and a square highlight on the left. Fully Rounded tabs and a matching highlight on the right.](assets/roundness.png)

With **Custom Size**, enter a value such as `6px` in **Tab Corner Size** or
**Folder Corner Size**. Both start at `8px`. Percentages and very large sizes
can give the + a slightly different curve because its highlight and the
tabs differ in size.

Changing folder corners from Zen's default also moves the folder icon and
name slightly inward. Essentials keep Zen's own shape.

### Preview your choices

The preview in the settings uses your sidebar colours. It updates as you
make changes and shows the +, a tab and a folder if you have one. Collapse
the sidebar to see the same preview with icons only.

![Settings with a live sidebar preview above the button, highlight, animation and corner choices.](assets/mod-settings.png)

## Compatibility and upgrades

- If a tall folder hides your ordinary tabs with **SuperPins 1.7.2**, turn
  off its **Keep pinned tabs at the top when scrolling** option or use
  [SuperPins 1.7.4 or later](https://github.com/YiftahCooper/Zen-Themes/tree/main/SuperPins).
- The mod uses JavaScript to keep the button and long lists in view and draw
  the preview. It makes no network requests. If you disable scripts in Sine,
  turn off **Keep the New Tab Button in View** so tall folders can't hide
  your tabs. Corners and highlights still work.
- The mod carries over older corner and width choices when its script runs.
  Since 1.0.9 the highlight always uses the tabs' corners. If you use 1.0.7's
  Zen-style highlight with scripts off and **Wide** has no effect, set
  `btrnewtab.zen-hover` to `false` in `about:config`.

Tested with Sine in fresh Linux profiles on Zen 1.26b, including short windows,
both button positions, a collapsed sidebar and switching back to tabs in
closed folders with SuperPins and Better Zen Folders installed. The main checks were
repeated on Zen 1.27.1b.

[Version history](CHANGELOG.md) · [Test results](VERIFICATION.md) · [Development notes](DEVELOPMENT.md)

## Credits and licence

A fork of
[Better New Tab button](https://github.com/themaster5209/zen-better-new-tab-button)
by **themaster5209** (`themaster_5209_` on Discord). Their stylesheet is kept here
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

Use the [Zen Mods installation guide](https://github.com/YiftahCooper/Zen-Mods#installation)
with **Enable installing JS from unofficial sources** turned on in Sine.

```text
https://github.com/YiftahCooper/zen-even-better-new-tab-button
```

For settings, open **Settings → More settings → Sine Mods** and click the
gear on the mod's card.
