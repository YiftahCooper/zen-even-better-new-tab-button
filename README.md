# Even Better New Tab Button

A [Sine](https://github.com/CosmoCreeper/Sine) mod for
[Zen Browser](https://zen-browser.app/). It keeps the New Tab (**+**) button in
view while you scroll a long list of tabs.

It is a fork of
[Better New Tab button](https://github.com/themaster5209/zen-better-new-tab-button)
by **themaster5209**. The look, the animations and the roundness settings are
theirs. This fork adds the "stay in view" feature. See [Credits](#credits).

*Version 1.0.7.*

<p align="center">
  <img src="assets/sticky-demo.gif" width="280" alt="Zen's sidebar with three pinned tabs and a long list of ordinary tabs. The ordinary tabs scroll down and back up while the + button above them stays in place. Then the pointer rests on the + button, which gets a grey highlight, and presses it, which makes it shrink a little.">
</p>
<p align="center"><em>The + button stays put while the tabs below it scroll. Pressing it shows Zen's usual highlight, and the button shrinks a little.</em></p>

## What it does

A little background first. Zen shows your tabs in a sidebar. At the top are
**pinned tabs** (tabs you keep) and **folders** (groups of pinned tabs); below
them, after a thin line, come your **ordinary tabs**. The **+** button that opens
a new tab sits between the two.

Normally, Zen's New Tab button scrolls away with your tabs. With this mod:

- The **+** button stays in place, just above your ordinary tabs. Only the
  ordinary tabs scroll.
- Pinned tabs and folders stay above the button. If they get very tall, they
  scroll in their own area, so at least two ordinary tabs stay in view (unless
  the window is very short; see Known problems).
- When you change tabs with the keyboard, the list scrolls to show the tab you
  picked.
- When you drag a tab to the top or bottom edge of the list, the list scrolls.
  Holding the tab over the + button also scrolls up.
- It works with the sidebar open or collapsed.
- The button still works as before: click, tooltip, keyboard focus, and the
  same hover and click colours.

<p align="center">
  <img src="assets/tall-pinned.png" width="280" alt="An open pinned folder called Reading fills most of the sidebar and has its own scroll bar. Below it are the + button and two ordinary tabs.">
</p>
<p align="center"><em>A tall pinned folder scrolls on its own. The + button and at least two ordinary tabs stay visible below it.</em></p>

<p align="center">
  <img src="assets/collapsed-sidebar.png" width="60" alt="The collapsed Zen sidebar: three pinned tab icons, a line, the + button, then a column of ordinary tab icons">
</p>
<p align="center"><em>Collapsed sidebar: the + button stays centred above the tabs.</em></p>

From the original mod, it also:

- hides the "New Tab" text, so the button shows only a centred **+**;
- makes the button shrink slightly when you click it;
- turns the **+** a quarter turn when you click it (you can switch this off);
- lets you choose how round the button, tabs and folders are.

## Install

You need Zen Browser with vertical tabs (Zen's normal layout) and
[Sine](https://github.com/CosmoCreeper/Sine), the mod manager for Zen.

1. **Keep Zen's New Tab button above the tabs.** This mod only works then.
   It is on by default, but check that Zen's **Show the new tab button in the
   tab list** and **Keep the new tab button above the tabs** are both on. (Older
   Zen versions call the second one **Move the new tab button to the top**.)

   ![Zen's settings with "Keep the new tab button above the tabs" turned on](assets/zen-setting-top.png)

2. **Allow Sine to run this mod's JavaScript** with Sine's setting **Enable
   installing JS from unofficial sources**. This mod is not in Sine's store, so
   Sine runs its small script only with this setting on.
3. **Install the mod** in Sine from this link, then restart Zen:

   ```text
   https://github.com/YiftahCooper/zen-even-better-new-tab-button
   ```

The mod's settings open from the gear on its card in Sine Mods. In Zen 1.25, the
**Mods** button in Zen's new settings window shows an empty page (a known Sine
problem); choose **More settings**, then **Sine Mods** in the list on the left,
or type `about:preferences#sineMods` in the address bar.

For general help with installing mods, see
[Zen-Mods: Installation](https://github.com/YiftahCooper/Zen-Mods#installation).

> [!WARNING]
> Sine's JavaScript setting is for **all** mods you install from a GitHub
> link, not just this one. Only turn it on if you trust those mods.

If you don't want to turn it on, you can still install the mod. Then switch off
**Keep the New Tab Button Visible While Tabs Scroll** (see Settings below). You
get the original mod's look, and the button scrolls with the tabs as usual.
Without the JavaScript, the "stay in view" feature does not work properly: for
example, tall pinned folders can hide your ordinary tabs.

What the JavaScript does: it helps the tab areas scroll correctly and fixes the
button's position after Zen starts. It does not change your settings, create
or move tabs, or connect to the internet.

## Settings

![The mod's settings: six checkboxes, the first five ticked, and a size box showing 8px under each of the three roundness options](assets/mod-settings.png)

*The settings, with the three roundness options switched on so that their size
boxes show. Those three start switched off.*

| Setting | Starts as | What it does |
| --- | --- | --- |
| **Animate the Plus Icon on Click** | On | The + turns a quarter turn while you hold the button down. |
| **Enable Custom Roundness for the New Tab Button** | Off | Turn on to choose how round the + button is. A box appears: **Customise How Round the New Tab Button Is (Default 8px)**. Type a size such as `8px` or `12px`. While the button is kept visible (below), an empty or invalid size uses 8px. |
| **Enable Custom Roundness for Tabs** | Off | The same, for tabs: **Customise How Round Tabs Are (Default 8px)**. Essentials are not changed. |
| **Enable Custom Roundness for Folders** | Off | The same, for folders: **Customise How Round Folders Are (Default 8px)**. It also moves the folder icon and name slightly inwards. |
| **Keep the New Tab Button Visible While Tabs Scroll** | On | This fork's main feature. Turn it off to let the button scroll away with the tabs, as in the original mod. |
| **Use Zen's Narrower, Rounder Highlight on the New Tab Button** | Off | Off: when you point at the + button, its grey highlight is wide, with gently rounded corners. On: the highlight is as wide as the tab highlights below it and as round as Zen's own button. Shown only while the setting above is on. If you set your own roundness for the New Tab button, that roundness is used. |

The button always shrinks slightly when clicked. That part has no setting.

![Two copies of the same sidebar with the pointer on the + button. Left: the setting off, a wide grey highlight with gently rounded corners that reaches further out than the tabs below. Right: the setting on, a highlight exactly as wide as the tab highlights below it, with rounder corners.](assets/hover-highlight.png)

*Left: **Use Zen's Narrower, Rounder Highlight** off (the default). Right: on.*

![Two copies of the same sidebar side by side. In both, the pointer rests on the + button so its grey highlight shows. On the left, with the roundness options off, the highlight and the selected tab have slightly rounded corners. On the right, at 18px, both are fully rounded at the ends.](assets/roundness.png)

*Left: roundness options off. Right: New Tab button and tabs set to `18px`.*

## Known problems

- **Bottom position is not supported.** If Zen's New Tab button is set to the
  bottom, your last tab can overlap the + button. Put the button at the top
  (step 1), or switch off **Keep the New Tab Button Visible While Tabs Scroll**.
- **SuperPins.** In the original SuperPins (version 1.7.2), the setting **Keep
  pinned tabs at the top when scrolling** can also make your ordinary tabs
  disappear below tall pinned folders. Updating this mod does not fix that.
  Turn that SuperPins setting off, or use the updated SuperPins (1.7.4) from
  [YiftahCooper/Zen-Themes](https://github.com/YiftahCooper/Zen-Themes/tree/main/SuperPins).
- **Very short windows with many Essentials.** If the window is very short
  and you have many Essentials (for example, 12 Essentials in a window about
  400 pixels tall), the + button can be cut off. This is not fixed yet.
- **Zen updates can break it.** Zen has no official way for mods to change its
  sidebar, so a future Zen update may break this mod. It was last checked on
  Zen 1.25.1b (December 2026), on its own and together with Better Zen Folders,
  Zen Icons and the Glance mods from
  [Zen-Mods](https://github.com/YiftahCooper/Zen-Mods): sidebar on the left and
  right, open and collapsed, light and dark, compact mode, and after a restart.

## Credits

This mod is a fork of
[Better New Tab button](https://github.com/themaster5209/zen-better-new-tab-button)
by **themaster5209** (Discord: `themaster_5209_`). Their stylesheet is kept
here unchanged, and so are their settings, apart from Title Case labels. Thanks also to
[CosmoCreeper](https://github.com/CosmoCreeper), who helped develop the
original. The original mod has a
[thread in the Zen Discord server](https://discord.com/channels/1088172780480114748/1404796233591296081).

This fork adds the "stay in view" feature, its settings, and the JavaScript
helper.

## Licence

The original mod was published without a licence. Its code (the stylesheet
before the line `=== Even Better New Tab Button: sticky extension ===`, and the
first seven settings) belongs to its author, themaster5209, and the licence
below does not cover it. This fork's own changes (the sticky extension of the
stylesheet, the JavaScript helper, the added settings, the tests and the
documentation) are under the [Mozilla Public License 2.0](LICENSE), the licence
of the other mods in [Zen-Mods](https://github.com/YiftahCooper/Zen-Mods).
[NOTICE](NOTICE) lists which file, and which part of a file, each applies to.

## For developers

Version history is in [CHANGELOG.md](CHANGELOG.md), test evidence in
[VERIFICATION.md](VERIFICATION.md), and how the mod works and how to test it in
[DEVELOPMENT.md](DEVELOPMENT.md).
