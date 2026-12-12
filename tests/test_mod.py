import hashlib
import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CSS_PATH = ROOT / "userChrome.css"
PREFERENCES_PATH = ROOT / "preferences.json"
THEME_PATH = ROOT / "theme.json"

UPSTREAM_COMMIT = "f1a23de04c7a63d14647b9626756ad58184bff19"
UPSTREAM_CSS_SHA256 = "1c1908174deb5ead45597e9d14f438d56014fe32ef3d3f01beb2ba1cfb244e73"
EXTENSION_DELIMITER = "\n\n/* === Even Better New Tab Button: sticky extension === */\n"

UPSTREAM_PREFERENCES = [
    {
        "type": "checkbox",
        "property": "btrnewtab.plusanim",
        "label": "Animate the plus icon on click",
        "defaultValue": True,
    },
    {
        "type": "checkbox",
        "property": "btrnewtab.enable-border-radius",
        "label": "Enable custom roundness for the New Tab button",
        "defaultValue": False,
    },
    {
        "type": "string",
        "property": "btrnewtab.border-radius",
        "defaultValue": "8px",
        "label": "Customise how round the new tab button is (default 8px)",
        "conditions": [
            {
                "if": {
                    "property": "btrnewtab.enable-border-radius",
                    "value": True,
                }
            }
        ],
    },
    {
        "type": "checkbox",
        "property": "btrtabs.enable-border-radius",
        "label": "Enable custom roundness for tabs",
        "defaultValue": False,
    },
    {
        "type": "string",
        "property": "btrtabs.border-radius",
        "defaultValue": "8px",
        "label": "Customise how round tabs are (default 8px)",
        "conditions": [
            {
                "if": {
                    "property": "btrtabs.enable-border-radius",
                    "value": True,
                }
            }
        ],
    },
    {
        "type": "checkbox",
        "property": "btrfolders.enable-border-radius",
        "label": "Enable custom roundness for folders",
        "defaultValue": False,
    },
    {
        "type": "string",
        "property": "btrfolders.border-radius",
        "defaultValue": "8px",
        "label": "Customise how round folders are (default 8px)",
        "conditions": [
            {
                "if": {
                    "property": "btrfolders.enable-border-radius",
                    "value": True,
                }
            }
        ],
    },
]

# 1.0.8 (8 December 2026): one control per thing. The original checkbox-and-size
# pairs became one dropdown each; the original size boxes stay (same property, type
# and 8px default) and show only for "custom". Upstream's plus-animation checkbox
# keeps its property, type and default.
CORNER_OPTIONS = ["zen", "0px", "4px", "8px", "999px", "custom"]
# 1.0.9: the highlight's corners always follow Tab Corners, so it only picks a width.
HIGHLIGHT_OPTIONS = ["wide", "tabs"]
REMOVED_PROPERTIES = {
    "btrnewtab.enable-border-radius", "btrtabs.enable-border-radius",
    "btrfolders.enable-border-radius", "btrnewtab.zen-hover",
}


def is_title_case(label):
    small = {"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to", "it", "px"}
    words = re.findall(r"[A-Za-z][A-Za-z']*", label.split("\n")[0])
    return all(w[0].isupper() or (i and w.lower() in small) for i, w in enumerate(words))


def without_label(preference):
    return {key: value for key, value in preference.items() if key != "label"}


def read_json(path: Path):
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


class UpstreamPreservationTests(unittest.TestCase):
    def test_css_before_extension_is_exact_pinned_upstream(self):
        css = CSS_PATH.read_text(encoding="utf-8")
        upstream_css, separator, _extension = css.partition(EXTENSION_DELIMITER)

        self.assertEqual(separator, EXTENSION_DELIMITER)
        self.assertEqual(
            hashlib.sha256(upstream_css.encode("utf-8")).hexdigest(),
            UPSTREAM_CSS_SHA256,
            f"CSS before the extension must remain byte-identical to {UPSTREAM_COMMIT}",
        )

    def test_settings_window_has_one_control_per_thing(self):
        preferences = read_json(PREFERENCES_PATH)
        by_property = {p["property"]: p for p in preferences if "property" in p}
        self.assertFalse(REMOVED_PROPERTIES & set(by_property))
        self.assertEqual(
            [p.get("property", p["type"]) for p in preferences],
            ["separator", "btrnewtab.sticky", "btrnewtab.highlight",
             "btrnewtab.plusanim", "separator", "btrtabs.corners", "btrtabs.border-radius",
             "btrfolders.corners", "btrfolders.border-radius"],
        )
        upstream = {p["property"]: p for p in UPSTREAM_PREFERENCES}
        plus = by_property["btrnewtab.plusanim"]
        self.assertEqual((plus["type"], plus["defaultValue"]), ("checkbox", True))
        self.assertEqual(by_property["btrnewtab.sticky"]["defaultValue"], True)
        highlight = by_property["btrnewtab.highlight"]
        self.assertEqual((highlight["type"], highlight["defaultValue"]), ("dropdown", "wide"))
        self.assertEqual([o["value"] for o in highlight["options"]], HIGHLIGHT_OPTIONS)
        # A width only matters while the button is kept in view.
        self.assertEqual(highlight["conditions"], [{"if": {"property": "btrnewtab.sticky", "value": True}}])
        for kind, dropdown, options, default in (
            ("btrtabs", "btrtabs.corners", CORNER_OPTIONS, "zen"),
            ("btrfolders", "btrfolders.corners", CORNER_OPTIONS, "zen"),
        ):
            with self.subTest(dropdown=dropdown):
                menu = by_property[dropdown]
                self.assertEqual(menu["type"], "dropdown")
                self.assertIs(menu["placeholder"], False)
                self.assertEqual(menu["defaultValue"], default)
                self.assertEqual([o["value"] for o in menu["options"]], options)
                size = by_property[kind + ".border-radius"]
                old = upstream[kind + ".border-radius"]
                self.assertEqual((size["type"], size["defaultValue"]), (old["type"], old["defaultValue"]))
                self.assertEqual(size["conditions"], [{"if": {"property": dropdown, "value": "custom"}}])
        for p in preferences:
            labels = [p["label"]] + [o["label"] for o in p.get("options", [])]
            for label in labels:
                with self.subTest(label=label):
                    self.assertTrue(is_title_case(label), label)
            if p["type"] != "separator":
                self.assertIn("\n", p["label"], "every setting has a description line")

    def test_highlight_corners_follow_tab_corners_and_it_only_sets_a_width(self):
        css = CSS_PATH.read_text(encoding="utf-8")
        _upstream, _sep, extension = css.partition(EXTENSION_DELIMITER)
        self.assertNotIn("--btrnewtab-border-radius", extension)
        self.assertNotIn("--btrnewtab-checked-radius", extension)
        # The button's corners never depend on its own old roundness checkbox: the
        # extension's rules come after upstream's and override it.
        self.assertNotIn("btrnewtab.enable-border-radius", extension)
        buttons = re.compile(r"#vertical-tabs-newtab-button\.toolbarbutton-1,\s*#tabs-newtab-button\.toolbarbutton-1 \{")
        found = [m.start() for m in buttons.finditer(extension)]
        gate = extension.index('@media (-moz-pref("btrtabs.corners", "0px")) or')
        # 1. Zen's Default: Zen's tab corners, always, first (so under the rest).
        self.assertIn("border-radius: var(--border-radius-medium, 14px) !important", extension[found[0]:found[0] + 200])
        self.assertNotIn("@media", extension[found[0] - 120:found[0]].split("*/")[-1])
        # 2. Without the script, 1.0.7's tab checkbox still shapes the tabs (upstream's
        #    rule); the button takes the same size.
        legacy = extension.index('@media (-moz-pref("btrtabs.enable-border-radius")) {')
        self.assertLess(found[0], legacy)
        self.assertLess(legacy, found[1])
        self.assertIn("border-radius: var(--btrtabs-border-radius) !important", extension[found[1]:found[1] + 200])
        self.assertLess(found[1], gate)
        # 3. Every Tab Corners choice: the tabs' own corner variable, for both buttons.
        self.assertLess(gate, found[2])
        self.assertLess(found[2], extension.index('@media (-moz-pref("btrfolders.corners", "0px")) or'))
        self.assertIn("border-radius: var(--btrntb-tab-radius) !important", extension[found[2]:found[2] + 200])
        # The highlight choice is only a width, kept in view. Old values that the
        # script would move keep their width without it.
        sticky = extension.index('@media (-moz-pref("btrnewtab.sticky"))')
        self.assertNotIn('"btrnewtab.highlight"', extension[:sticky])
        rule = extension.index('@media (-moz-pref("btrnewtab.highlight", "tabs")) or (-moz-pref("btrnewtab.highlight", "tabs-custom")) or', sticky)
        self.assertIn('((-moz-pref("btrnewtab.zen-hover")) and (not (-moz-pref("btrnewtab.highlight", "custom"))))', extension[rule:rule + 300])
        block = extension[rule:extension.index("}\n    }", rule)]
        self.assertIn('[zen-sidebar-expanded="true"]', block)
        self.assertIn("margin-inline: calc(var(--zen-toolbox-padding, 5px) + 4px) !important", block)
        self.assertNotIn("border-radius", block)
        self.assertEqual(extension.count('-moz-pref("btrnewtab.highlight"'), 3)

    def test_every_corner_choice_sets_a_radius_and_opens_the_gate(self):
        css = CSS_PATH.read_text(encoding="utf-8")
        _upstream, _sep, extension = css.partition(EXTENSION_DELIMITER)
        for kind, var in (("btrtabs", "--btrntb-tab-radius"), ("btrfolders", "--btrntb-folder-radius")):
            for value in CORNER_OPTIONS[1:]:
                with self.subTest(kind=kind, value=value):
                    self.assertRegex(extension, re.escape(f'@media (-moz-pref("{kind}.corners", "{value}")) {{ :root {{ {var}:'))
                    gate = extension[extension.index(f'@media (-moz-pref("{kind}.corners", "0px")) or'):]
                    self.assertIn(f'(-moz-pref("{kind}.corners", "{value}"))', gate.split("{")[0])
            self.assertNotIn(f'"{kind}.corners", "zen"', extension)
            # Custom passes the size on with no fallback, as 1.0.7 used it directly:
            # inherit, blank or invalid sizes give the same corners as in 1.0.7.
            size = "--btrtabs-border-radius" if kind == "btrtabs" else "--btrfolders-border-radius"
            self.assertIn(f'@media (-moz-pref("{kind}.corners", "custom")) {{ :root {{ {var}: var({size}); }} }}', extension)


class ExternalButtonCssContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        css = CSS_PATH.read_text(encoding="utf-8")
        _upstream, separator, cls.extension = css.partition(EXTENSION_DELIMITER)
        if separator != EXTENSION_DELIMITER:
            cls.extension = ""

    def test_extension_uses_zen_external_control_outside_workspace_scrolling(self):
        self.assertIn("#zen-tabs-wrapper", self.extension)
        self.assertIn("#tabbrowser-arrowscrollbox", self.extension)
        self.assertIn("#tabs-newtab-button", self.extension)
        self.assertIn("#vertical-tabs-newtab-button", self.extension)
        self.assertNotIn("#tabbrowser-arrowscrollbox-periphery", self.extension)

        inner_button = re.search(
            r"#tabs-newtab-button\s*\{([^{}]*)\}",
            self.extension,
            re.DOTALL,
        )
        self.assertIsNotNone(inner_button)
        self.assertIn("display: none !important", inner_button.group(1))

        external_button = re.search(
            r"#vertical-tabs-newtab-button\.toolbarbutton-1\s*\{([^{}]*)\}",
            self.extension,
            re.DOTALL,
        )
        self.assertIsNotNone(external_button)
        self.assertIn("display: flex !important", external_button.group(1))
        self.assertIn("flex: 0 0 auto !important", external_button.group(1))
        self.assertIn(
            "z-index: 1",
            external_button.group(1),
            "Zen's absolutely positioned workspace otherwise covers the bottom button's hit target",
        )

    def test_extension_makes_the_native_arrowscrollbox_the_clipped_flex_child(self):
        self.assertIn('@media (-moz-pref("btrnewtab.sticky"))', self.extension)
        wrapper = re.search(
            r"#zen-tabs-wrapper\s*\{([^{}]*)\}",
            self.extension,
            re.DOTALL,
        )
        self.assertIsNotNone(wrapper)
        self.assertIn("display: flex !important", wrapper.group(1))
        self.assertIn("flex-direction: column !important", wrapper.group(1))
        self.assertIn("min-height: 0 !important", wrapper.group(1))
        self.assertIn("overflow: hidden !important", wrapper.group(1))
        self.assertNotIn("background", wrapper.group(1))

        arrowscrollbox = re.search(
            r"#tabbrowser-arrowscrollbox\s*\{([^{}]*)\}",
            self.extension,
            re.DOTALL,
        )
        self.assertIsNotNone(arrowscrollbox)
        self.assertIn("flex: 1 1 auto !important", arrowscrollbox.group(1))
        self.assertIn("min-height: 0 !important", arrowscrollbox.group(1))
        self.assertIn("overflow: hidden !important", arrowscrollbox.group(1))
        self.assertNotRegex(
            arrowscrollbox.group(1),
            r"\bposition\s*:",
            "positioning this element changes Zen's workspace containing block "
            "and widens every ordinary tab by twice --zen-toolbox-padding",
        )

    def test_bottom_workspace_stops_before_the_button_row(self):
        sticky = self.extension.split('@media (-moz-pref("btrnewtab.sticky")) and (-moz-pref("zen.tabs.vertical")) and (-moz-pref("zen.tabs.show-newtab-vertical")) {', 1)[1]
        bottom = sticky.split('@media not (-moz-pref("zen.view.show-newtab-button-top")) {', 1)[1]
        self.assertRegex(bottom, r"#tabbrowser-arrowscrollbox\s*\{\s*position: relative !important;")
        self.assertRegex(bottom, r"#tabbrowser-arrowscrollbox > zen-workspace\s*\{\s*width: 100% !important;")

    def test_native_top_preference_anchors_button_before_active_normal_tabs(self):
        top_media = re.search(
            r'@media \(-moz-pref\("zen\.view\.show-newtab-button-top"\)\)\s*\{(.*)\n\s*\}',
            self.extension,
            re.DOTALL,
        )
        self.assertIsNotNone(top_media)
        top_rules = top_media.group(1)
        self.assertNotIn(
            "order: -1",
            top_rules,
            "reordering the external button moves it under Zen's absolutely positioned Essentials region",
        )

        self.assertIsNone(
            re.search(
                r"#zen-tabs-wrapper\s*\{[^{}]*\bposition\s*:",
                top_rules,
                re.DOTALL,
            ),
            "positioning the wrapper changes Zen's workspace containing block "
            "and widens every ordinary tab by twice --zen-toolbox-padding",
        )

        normal_tabs = re.search(
            r'#tabbrowser-arrowscrollbox > zen-workspace\[active="true"\]\s*'
            r'\.zen-workspace-normal-tabs-section\s*\{([^{}]*)\}',
            top_rules,
            re.DOTALL,
        )
        self.assertIsNotNone(normal_tabs)
        self.assertIn("anchor-name: --btrnewtab-active-normal", normal_tabs.group(1))
        self.assertIn("flex: 1 1 0 !important", normal_tabs.group(1))
        self.assertIn(
            "min-height: calc(2 * (var(--tab-min-height, 36px) + 2 * "
            "var(--tab-margin-block, var(--tab-block-margin, 2px)))) !important",
            normal_tabs.group(1),
        )
        self.assertIn("overflow-y: auto !important", normal_tabs.group(1))
        self.assertRegex(
            normal_tabs.group(1),
            r"margin-block-start:\s*"
            r"calc\(var\(--btrnewtab-button-height\) \+\s*"
            r"2 \* var\(--btrnewtab-button-block-margin\)\) !important",
        )

        workspace_scroller = re.search(
            r'#tabbrowser-arrowscrollbox > zen-workspace\[active="true"\] >\s*'
            r'arrowscrollbox\.workspace-arrowscrollbox\s*\{([^{}]*)\}',
            top_rules,
            re.DOTALL,
        )
        self.assertIsNotNone(workspace_scroller)
        self.assertIn("overflow-y: hidden !important", workspace_scroller.group(1))
        self.assertIn("flex-basis: 100% !important", workspace_scroller.group(1))

        pinned_tabs = re.search(
            r'#tabbrowser-arrowscrollbox > zen-workspace\[active="true"\]\s*'
            r'\.zen-workspace-pinned-tabs-section\s*\{([^{}]*)\}',
            top_rules,
            re.DOTALL,
        )
        self.assertIsNotNone(pinned_tabs)
        self.assertIn("flex: 0 1 auto !important", pinned_tabs.group(1))
        self.assertIn("min-height: 0 !important", pinned_tabs.group(1))
        self.assertIn("overflow-y: auto !important", pinned_tabs.group(1))

        external_button = re.search(
            r'#vertical-tabs-newtab-button\.toolbarbutton-1\s*\{([^{}]*)\}',
            top_rules,
            re.DOTALL,
        )
        self.assertIsNotNone(external_button)
        self.assertIn("position: absolute !important", external_button.group(1))
        self.assertIn(
            "position-anchor: --btrnewtab-active-normal",
            external_button.group(1),
        )
        self.assertIn("bottom: anchor(top) !important", external_button.group(1))
        self.assertIn(
            "inset-inline-start: anchor(start) !important",
            external_button.group(1),
        )
        self.assertIn(
            "inset-inline-end: anchor(end) !important",
            external_button.group(1),
        )
        self.assertNotIn(
            "width: auto",
            external_button.group(1),
            "the top-positioning rule must not replace Zen's native collapsed button width",
        )

        collapsed_button = re.search(
            r':root:not\(\[zen-sidebar-expanded="true"\]\)\s*'
            r'#vertical-tabs-newtab-button\.toolbarbutton-1\s*\{([^{}]*)\}',
            top_rules,
            re.DOTALL,
        )
        self.assertIsNotNone(collapsed_button)
        self.assertIn(
            "left: anchor(center) !important",
            collapsed_button.group(1),
        )
        self.assertIn("translate: -50% 0 !important", collapsed_button.group(1))

    def test_sticky_slot_survives_zen_spacing_token_renames(self):
        tabbrowser_tabs = re.search(
            r"#tabbrowser-tabs\s*\{([^{}]*)\}",
            self.extension,
            re.DOTALL,
        )
        self.assertIsNotNone(tabbrowser_tabs)
        self.assertRegex(
            tabbrowser_tabs.group(1),
            r"--btrnewtab-button-block-margin:\s*"
            r"var\(--tab-margin-block, var\(--tab-block-margin, 2px\)\)",
        )
        self.assertIn(
            "--btrnewtab-button-height: var(--tab-min-height, 36px)",
            tabbrowser_tabs.group(1),
        )

        external_button = re.search(
            r"#vertical-tabs-newtab-button\.toolbarbutton-1\s*\{([^{}]*)\}",
            self.extension,
            re.DOTALL,
        )
        self.assertIsNotNone(external_button)
        self.assertIn(
            "min-height: var(--btrnewtab-button-height) !important",
            external_button.group(1),
        )
        self.assertIn(
            "margin-block: var(--btrnewtab-button-block-margin) !important",
            external_button.group(1),
        )

    def test_extension_does_not_control_the_native_separator(self):
        for native_separator_contract in (
            ".pinned-tabs-container-separator",
            "[hide-separator]",
            "cmd_zenCloseUnpinnedTabs",
        ):
            with self.subTest(native_separator_contract=native_separator_contract):
                self.assertNotIn(
                    native_separator_contract,
                    self.extension,
                    "the sticky extension must work with either Zen's separator or an unrelated mod that removes it",
                )

    def test_external_button_is_transparent_until_native_interaction_states(self):
        button = re.search(
            r"#vertical-tabs-newtab-button\.toolbarbutton-1\s*\{([^{}]*)\}",
            self.extension,
            re.DOTALL,
        )
        self.assertIsNotNone(button)
        self.assertIn("background: transparent !important", button.group(1))

        hover_rule = re.search(
            r"#vertical-tabs-newtab-button\.toolbarbutton-1:hover::after\s*\{([^{}]*)\}",
            self.extension,
            re.DOTALL,
        )
        self.assertIsNotNone(hover_rule)
        self.assertIn(
            "var(--toolbarbutton-background-color-hover, var(--toolbarbutton-hover-background)) !important",
            hover_rule.group(1),
        )

        active_rule = re.search(
            r"#vertical-tabs-newtab-button\.toolbarbutton-1:is\(:active, \[open\], \[checked\]\)::after\s*\{([^{}]*)\}",
            self.extension,
            re.DOTALL,
        )
        self.assertIsNotNone(active_rule)
        self.assertIn(
            "var(--toolbarbutton-background-color-active, var(--toolbarbutton-active-background)) !important",
            active_rule.group(1),
        )

        child_state_rule = re.search(
            r"#vertical-tabs-newtab-button\.toolbarbutton-1:is\(:hover, :active, \[open\], \[checked\]\)\s*"
            r":is\(\.toolbarbutton-icon, \.toolbarbutton-text\)\s*\{([^{}]*)\}",
            self.extension,
            re.DOTALL,
        )
        self.assertIsNotNone(
            child_state_rule,
            "Zen's full-width button surface requires the icon's generic Firefox hover surface to stay transparent",
        )
        self.assertIn("background: transparent !important", child_state_rule.group(1))

        for rejected_background in (
            "var(--zen-colors-tertiary",
            "var(--zen-main-browser-background-toolbar",
            "var(--zen-sidebar-background",
            "Canvas",
        ):
            with self.subTest(rejected_background=rejected_background):
                self.assertNotIn(rejected_background, self.extension)

    def test_only_the_highlight_and_icon_shrink_on_press(self):
        both = ":is(#tabs-newtab-button, #vertical-tabs-newtab-button).toolbarbutton-1"
        highlight = self.extension.split(both + "::after {")[1].split("}")[0]
        self.assertIn("pointer-events: none", highlight)
        self.assertIn("border-radius: inherit", highlight)
        self.assertIn("corner-shape: inherit", highlight)
        self.assertIn("transition: scale 0.1s ease-out", highlight)
        self.assertIn(
            f"{both}:active::after,\n{both}:active .toolbarbutton-icon {{\n    scale: 0.95;",
            self.extension,
        )
        # Override the original mod's transform and Zen's independent scale.
        scrolling = self.extension.split("#tabs-newtab-button.toolbarbutton-1:hover:active,")[1].split("}")[0]
        self.assertIn("transform: translateX(0) !important", scrolling)
        self.assertIn("scale: none !important", scrolling)
        sticky = self.extension.split("#vertical-tabs-newtab-button.toolbarbutton-1 {")[1].split("}")[0]
        self.assertIn("transform: none !important", sticky)
        self.assertNotRegex(self.extension, r"transform:\s*scale\(")

    def test_external_button_preserves_plus_animation(self):
        self.assertIn("transition: transform 0.15s ease-in-out, scale 0.1s ease-out !important", self.extension)
        icon_rule = re.search(
            r"#vertical-tabs-newtab-button\.toolbarbutton-1 \.toolbarbutton-icon\s*\{([^{}]*)\}",
            self.extension,
            re.DOTALL,
        )
        self.assertIsNotNone(icon_rule)
        self.assertIn("transform: translateX(0) rotate(0deg) !important", icon_rule.group(1))

        plus_media = re.search(
            r'@media \(-moz-pref\("btrnewtab\.plusanim"\)\)\s*\{\s*'
            r'#vertical-tabs-newtab-button\.toolbarbutton-1:active \.toolbarbutton-icon\s*\{([^{}]*)\}',
            self.extension,
            re.DOTALL,
        )
        self.assertIsNotNone(plus_media)
        self.assertIn("transform: translateX(0) rotate(90deg) !important", plus_media.group(1))

    def test_reduced_motion_disables_both_button_effects(self):
        reduced = self.extension.split("@media (prefers-reduced-motion: reduce)", 1)[1]
        for control in ("#tabs-newtab-button", "#vertical-tabs-newtab-button"):
            self.assertIn(control, reduced)
        for prop in ("scale", "transition", "transform"):
            self.assertIn(f"{prop}: none !important", reduced)

    def test_tab_corners_do_not_round_the_folder_list(self):
        self.assertRegex(
            self.extension,
            r"zen-folder > \.tab-group-container\s*\{\s*border-radius: 0 !important;",
        )

    def test_licence_boundary_is_stated_after_the_delimiter(self):
        self.assertTrue(self.extension.lstrip().startswith("/* Licence: from this line to the end"))
        self.assertIn("not covered by the MPL", self.extension)

    def test_extension_avoids_failed_positioning_and_hardcoded_styling(self):
        self.assertTrue(self.extension, "the independently designed extension must exist")
        forbidden_literals = (
            "position: sticky",
            "position: fixed",
            "zen-newtab-button-bottom",
            "anchor-size(",
            "anchor-scope:",
        )
        for forbidden in forbidden_literals:
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, self.extension)

        self.assertIsNone(
            re.search(
                r"(?i)(?:background|background-color|color|border-color)\s*:\s*(?:#|rgba?\()",
                self.extension,
            )
        )


class MetadataContractTests(unittest.TestCase):
    def test_theme_has_independent_release_identity(self):
        theme = read_json(THEME_PATH)

        self.assertEqual(theme["id"], "7f126d94-71d0-4c21-9de6-64f933edf185")
        self.assertNotEqual(theme["id"], "bada16c1-3b14-483b")
        self.assertEqual(theme["name"], "Even Better New Tab Button")
        self.assertEqual(theme["version"], "1.0.12")
        self.assertEqual(
            theme["homepage"],
            "https://github.com/YiftahCooper/zen-even-better-new-tab-button",
        )
        self.assertEqual(theme["style"], {"chrome": "userChrome.css"})
        self.assertEqual(theme["ai"], "yes")

    def test_sine_loads_the_layout_runtime_only_in_browser_windows(self):
        theme = read_json(THEME_PATH)
        self.assertEqual(theme.get("scripts"), {
            "newtab-layout.uc.mjs": {
                "include": ["chrome://browser/content/browser.xhtml"]
            },
            "settings-preview.uc.js": {
                "include": ["about:preferences*", "about:settings*"]
            },
        })
        self.assertIs(theme.get("supportsUnload"), True)
        self.assertTrue((ROOT / "newtab-layout.uc.mjs").is_file())
        self.assertTrue((ROOT / "settings-preview.uc.js").is_file())


if __name__ == "__main__":
    unittest.main()
