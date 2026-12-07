# Even Better New Tab Button

A [Sine](https://github.com/CosmoCreeper/Sine) mod for
[Zen Browser](https://zen-browser.app/). It keeps the New Tab (**+**) button in
view while you scroll a long list of tabs.

It is a fork of
[Better New Tab button](https://github.com/themaster5209/zen-better-new-tab-button)
by **themaster5209**. The look, the animations and the roundness settings are
theirs. This fork adds the "stay in view" feature. See [Credits](#credits).

<p align="center">
  <img src="assets/sticky-demo.gif" width="280" alt="Zen's sidebar with three pinned tabs and a long list of ordinary tabs. The ordinary tabs scroll down and back up while the + button above them stays in place. Then the pointer rests on the + button, which gets a grey highlight, and presses it, which makes it shrink a little.">
</p>
<p align="center"><em>The + button stays put while the tabs below it scroll. Pressing it shows Zen's usual highlight, and the button shrinks a little.</em></p>

## What it does

Normally, Zen's New Tab button scrolls away with your tabs. With this mod:

- The **+** button stays in place, just above your ordinary tabs. Only the
  ordinary tabs scroll.
- Pinned tabs and folders stay above the button. If they get very tall, they
  scroll in their own area, so you can always see at least two ordinary tabs.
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
3. **Install the mod** in Sine from this link:

   ```text
   https://github.com/YiftahCooper/zen-even-better-new-tab-button
   ```

For general help with installing mods, see
[Zen-Mods: Installation](https://github.com/YiftahCooper/Zen-Mods#installation).

> [!WARNING]
> Sine's JavaScript setting is for **all** mods you install from a GitHub
> link, not just this one. Only turn it on if you trust those mods.

If you don't want to turn it on, you can still install the mod. Then switch off
**Keep the New Tab button visible while tabs scroll** (see Settings below). You
get the original mod's look, and the button scrolls with the tabs as usual.
Without the JavaScript, the "stay in view" feature does not work properly: for
example, tall pinned folders can hide your ordinary tabs.

What the JavaScript does: it helps the tab areas scroll correctly and fixes the
button's position after Zen starts. It does not change your settings, create
or move tabs, or connect to the internet.

## Settings

![The mod's settings: five checkboxes, all ticked, and a size box showing 8px under each of the three roundness options](assets/mod-settings.png)

*The settings, with the three roundness options switched on so that their size
boxes show. Those three start switched off.*

| Setting | Starts as | What it does |
| --- | --- | --- |
| **Animate the plus icon on click** | On | The + turns a quarter turn while you hold the button down. |
| **Enable custom roundness for the New Tab button** | Off | Turn on to choose how round the + button is. A box appears: **Customise how round the new tab button is (default 8px)**. Type a size such as `8px` or `12px`. |
| **Enable custom roundness for tabs** | Off | The same, for tabs: **Customise how round tabs are (default 8px)**. Essentials are not changed. |
| **Enable custom roundness for folders** | Off | The same, for folders: **Customise how round folders are (default 8px)**. It also moves the folder icon and name slightly inwards. |
| **Keep the New Tab button visible while tabs scroll** | On | This fork's main feature. Turn it off to let the button scroll away with the tabs, as in the original mod. |

The button always shrinks slightly when clicked. That part has no setting.

![Two copies of the same sidebar side by side. In both, the pointer rests on the + button so its grey highlight shows. On the left, with the roundness options off, the highlight and the selected tab have slightly rounded corners. On the right, at 18px, both are fully rounded at the ends.](assets/roundness.png)

*Left: roundness options off. Right: New Tab button and tabs set to `18px`.*

## Known problems

- **Bottom position is not supported.** If Zen's New Tab button is set to the
  bottom, your last tab can overlap the + button. Put the button at the top
  (step 1), or switch off **Keep the New Tab button visible while tabs scroll**.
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
  Zen 1.24.1b.

## Credits

This mod is a fork of
[Better New Tab button](https://github.com/themaster5209/zen-better-new-tab-button)
by **themaster5209** (Discord: `themaster_5209_`). Their stylesheet and their
settings are kept here unchanged. Thanks also to
[CosmoCreeper](https://github.com/CosmoCreeper), who helped develop the
original. The original mod has a
[thread in the Zen Discord server](https://discord.com/channels/1088172780480114748/1404796233591296081).

This fork adds the "stay in view" feature, its setting, and the JavaScript
helper.

## For developers

- Version history: [CHANGELOG.md](CHANGELOG.md).
- Test evidence and limits for each version: [VERIFICATION.md](VERIFICATION.md).
- Design notes: [docs/superpowers](docs/superpowers).

The CSS and first seven preferences before the isolated extension are preserved
byte-for-byte from upstream commit
`f1a23de04c7a63d14647b9626756ad58184bff19`.

The small JavaScript module supplies a Gecko shadow-slot sizing rule and
keyboard/drag-edge scrolling support. Its behavior is enabled only for vertical
tabs with sticky mode and top placement enabled. It does not write preferences,
create or move tabs, replace native tab methods, or make network requests. Sine
unloading removes its style and releases its input listeners. CSS alone is not
the complete tall-folder repair; if the module cannot load, disable sticky mode.

Tests:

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
