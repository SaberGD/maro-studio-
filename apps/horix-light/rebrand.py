#!/usr/bin/env python3
"""Rebrand an unpacked LightCraft source tree as Horix Light (Saber Group).

Usage: python3 -I apps/horix-light/rebrand.py <path-to-lightcraft-source>

Every edit is an exact find/replace that must match, so an upstream change that moves the code
fails loudly here instead of silently shipping the old branding. Run it on a fresh copy of the
source; it is not meant to run twice on the same tree.

What it changes (UI only; licence files stay as the licences require):
  - "LightCraft" -> "Horix Light" in every user-visible string and translation.
  - The ArtCraft Discord / website / GitHub links -> Saber Group (Facebook, website, WhatsApp) and
    the HORIX download page.
  - The HORIX falcon app icon (apps/horix-light/assets/app-icon/) everywhere the app shows or
    packages its icon.
  - HORIX's own dark theme (hx.UI) on the default Charcoal theme, Vision Amber accent and sharp
    corners, so the family looks like one program.
  - No update check against upstream's releases (craft-update, 0.16+): Help > Check for Updates
    opens the HORIX downloads page; updates come from HORIX Launcher.
  - No AI Agents settings or link through ArtCraft Launcher's switch (0.23).
  - Web page: title, favicon, HORIX loading screen.
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "horix-common"))
import horix_rebrand as hx  # noqa: E402

APP_NAME = "Horix Light"
# The name on the web loading screen (its status line), as the HORIX family writes it.
LOADER_NAME = "HORIX Light"
PRODUCT_LINE = "THE PHOTO DEVELOPER"
CODE = ["crates/**/*.rs", "apps/**/*.rs", "crates/ui-egui/locales/*.json"]
WEB = "apps/lightcraft-web/index.html"


def links(root: Path) -> None:
    hx.edit(root, "crates/ui-egui/src/links.rs", [
        ('pub const DISCORD: &str = "https://discord.gg/artcraft";', f'pub const DISCORD: &str = "{hx.FACEBOOK}";'),
        ('pub const WEBSITE: &str = "https://getartcraft.com";', f'pub const WEBSITE: &str = "{hx.SABER_SITE}";'),
        ('pub const APP_PAGE: &str = "https://getartcraft.com/apps/lightcraft";', f'pub const APP_PAGE: &str = "{hx.DOWNLOADS_PAGE}";'),
        ('pub const GITHUB: &str = "https://github.com/storytold/lightcraft";', f'pub const GITHUB: &str = "{hx.WHATSAPP}";'),
        # Help and feedback stay useful: the user guide upstream wrote, and our WhatsApp.
        ('pub const FEEDBACK: &str = "https://github.com/storytold/lightcraft/issues/new";', f'pub const FEEDBACK: &str = "{hx.WHATSAPP}";'),
    ])
    # Labels (UI, tests and translation keys alike); before rename(), which changes the name.
    hx.replace_everywhere(root, ["crates/**/*.rs", "apps/**/*.rs"], [
        ("Join the ArtCraft Discord…", "Saber Group Academy on Facebook…"),
        ("Join the ArtCraft Discord", "Saber Group Academy on Facebook"),
        ("Join the ArtCraft community on Discord", "Saber Group Academy on Facebook"),
        ("ArtCraft — more creative apps", "Saber Group Academy — courses and services"),
        ("ArtCraft Website", "Saber Group Academy Website"),
        ("LightCraft on GitHub", "Contact Us: Courses & Services"),
        ("Source code on GitHub", "Contact us on WhatsApp"),
        ('tr("LightCraft website"), crate::links::APP_PAGE)', 'tr("Download the desktop app (Windows / Mac)"), crate::links::APP_PAGE)'),
        ('("app.website", "LightCraft Website"', '("app.website", "Download the Desktop App (Windows / Mac)"'),
    ])
    hx.edit(root, "crates/ui-egui/src/dialogs.rs", [
        # tr_format! only takes the format strings its catalog knows, so the licence line stays
        # and the Saber Group line goes above it, in About's "built with" text.
        ('        .built_with(crate::i18n::tr_format!(\n'
         '            "MIT OR Apache-2.0. Fonts: {} (OFL). Icons: original.",\n'
         '            crate::theme::font_credits(app.chinese_font.is_some())\n'
         '        ));\n',
         '        .built_with(format!(\n'
         '            "{}\\n{}",\n'
         '            crate::i18n::tr("By Saber Group. Built on open-source software."),\n'
         '            crate::i18n::tr_format!("MIT OR Apache-2.0. Fonts: {} (OFL). Icons: original.", crate::theme::font_credits(app.chinese_font.is_some()))\n'
         '        ));\n'),
    ])


def theme(root: Path) -> None:
    rel = "crates/ui-egui/src/theme.rs"
    path = root / rel
    text = path.read_text(encoding="utf-8")
    start = text.index("impl Default for Tokens {")
    end = text.index("top_bar_h:", start)
    block = text[start:end]
    U = hx.UI  # HORIX's own greys and its amber accent: the family looks like one program.
    rgb = lambda v: f"Color32::from_rgb(0x{v >> 16:02x}, 0x{(v >> 8) & 255:02x}, 0x{v & 255:02x})"
    for field, old, new in [
        ("chrome", 0x2D2D2D, U["chrome"]),
        ("canvas", 0x1C1C1C, U["canvas"]),
        ("grid_bg", 0x0F0F0F, U["canvas"]),
        ("cell", 0x1C1C1C, U["card"]),
        ("cell_selected", 0x2D2D2D, U["pressed"]),
        ("divider", 0x1C1C1C, U["edge"]),
        ("inset", 0x232323, U["dock"]),
        ("field", 0x222222, U["field"]),
        ("field_border", 0x3C3C3C, U["field_border"]),
        ("button", 0x242424, U["field"]),
        ("button_border", 0x4C4C4C, U["field_border"]),
        ("hover", 0x3A3A3A, U["hover"]),
        ("pressed", 0x3F3F3F, U["pressed"]),
        ("tool_active", 0x3F3F3F, U["pressed"]),
        ("text", 0xE2E2E2, U["text"]),
        ("text_label", 0xBCBCBC, 0xC4C4CC),
        ("text_dim", 0x8E8E8E, U["text_dim"]),
        ("text_disabled", 0x5C5C5C, U["text_faint"]),
        ("icon", 0x9A9A9A, U["icon"]),
        ("accent", 0x0165DD, hx.AMBER),
        ("caution", 0xE3A83C, hx.AMBER),
    ]:
        old_line = f"            {field}: {rgb(old)},"
        if block.count(old_line) != 1:
            hx.fail(f"{rel}: default tokens: expected once: {old_line}")
        block = block.replace(old_line, f"            {field}: {rgb(new)},")
    path.write_text(text[:start] + block + text[end:], encoding="utf-8")
    hx.edit(root, rel, [
        ('ThemeKind::Charcoal => "Charcoal",', 'ThemeKind::Charcoal => "HORIX",'),
        # Sharp corners, as HORIX's.
        ("    v.window_corner_radius = CornerRadius::same(6);\n    v.menu_corner_radius = CornerRadius::same(6);",
         "    v.window_corner_radius = CornerRadius::same(4);\n    v.menu_corner_radius = CornerRadius::same(3);"),
    ])


def drop_branded_translations_json(root: Path) -> int:
    n = 0
    for path in hx.files(root, ["crates/ui-egui/locales/*.json"]):
        if path.name.endswith("-formats.json"):
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        keep = {k: v for k, v in data.items() if not (isinstance(v, str) and hx.UPSTREAM_IN_TRANSLATION.search(v))}
        n += len(data) - len(keep)
        path.write_text(json.dumps(keep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return n


def web(root: Path) -> None:
    icons = HERE / "assets/app-icon"
    # HORIX's loading screen (horix_rebrand.horix_loader), with this app's badge beside the logo.
    loading, loader_css, loader_script = hx.horix_loader(
        LOADER_NAME, PRODUCT_LINE, box="lightcraft_loading", stalled="lightcraft_stalled", status="horix_loading_text", badge=hx.icon_badge(HERE))
    hx.edit(root, WEB, [
        ('<link rel="icon" href="data:,">', f'<link rel="icon" href="{hx.favicon_data_uri(icons)}">'),
        ("background: #1c1c1c;", "background: #0E0E0F;"),
        ('color: #b8b8b8; font: 15px/1.4 system-ui, -apple-system, "Segoe UI", sans-serif; pointer-events: none;\n    }',
         'color: #96969E; font: 15px/1.4 system-ui, -apple-system, "Segoe UI", sans-serif; pointer-events: none;\n'
         '      background: #0E0E0F; flex-direction: column;\n    }\n' + loader_css),
        # The script right after the screen (patches/50-horix-ai edits the end of the page).
        ('<div id="lightcraft_loading">Loading LightCraft…</div>', f'<div id="lightcraft_loading">\n    {loading}\n  </div>\n' + loader_script.rstrip("\n")),
        ('const el = document.getElementById("lightcraft_loading");', 'const el = document.getElementById("horix_loading_text");'),
    ])


def updates(root: Path) -> None:
    """Upstream's updater (craft-update, 0.16+) checks LightCraft's own releases and can install
    them over the app: Horix Light takes its new versions from HORIX Launcher and the HORIX
    downloads page instead. No check at start, and Help > Check for Updates opens the page."""
    hx.edit(root, "apps/lightcraft/src/main.rs", [
        ("                app.set_startup_update_check(!nightly && !skip_update_check && app.ui.settings.check_for_updates_at_start);\n",
         "                // Horix Light: no check of upstream's releases (Help > Check for Updates opens the HORIX downloads page).\n"
         "                let _ = skip_update_check;\n"
         "                app.set_startup_update_check(false);\n"),
    ])
    # Settings › General's "Check for updates at start" (0.23) would switch nothing: not shown.
    hx.edit(root, "crates/ui-egui/src/dialogs/settings/general.rs", [
        ('    #[cfg(not(target_arch = "wasm32"))]\n'
         '    if !crate::channel::is_nightly() {\n'
         '        check(ui, "settings.checkForUpdatesAtStart", &mut app.ui.settings.check_for_updates_at_start, "Check for updates at start");\n'
         '    }\n',
         ""),
    ])
    hx.edit(root, "crates/ui-egui/src/menus/run.rs", [
        ('        "app.checkForUpdates" => crate::updates_ui::check(app),\n',
         f'        "app.checkForUpdates" => crate::links::open(app, "{hx.DOWNLOADS_PAGE}"),\n'),
    ])
    hx.edit(root, "crates/ui-egui/src/dialogs/updates_ui.rs", [
        ("pub(crate) fn check(app: &mut LightcraftApp)",
         "#[allow(dead_code)] // Horix Light: Help > Check for Updates opens the HORIX downloads page.\npub(crate) fn check(app: &mut LightcraftApp)"),
    ])


def agents(root: Path) -> None:
    """AI agents in the open window (0.23) answer only to the switch in ArtCraft Launcher, which
    HORIX users do not have: no Settings › AI Agents tab (its text names that launcher) and no watch
    of that launcher's list. `--control` and lightcraft-cli work as before."""
    hx.edit(root, "crates/ui-egui/src/dialogs/settings.rs", [
        ('    ("agents", "AI Agents"),\n', ""),
    ])
    hx.edit(root, "apps/lightcraft/src/main.rs", [
        ("                if !nightly && !in_memory {\n"
         "                    app = app.with_agents(agents(control_port, &cc.egui_ctx));\n"
         "                }\n",
         "                // Horix Light: no agent link through ArtCraft Launcher's switch.\n"),
        ("fn agents(control_port: Option<u16>, ctx: &egui::Context)",
         "#[allow(dead_code)] // Horix Light: not started (see where the window is built).\n"
         "fn agents(control_port: Option<u16>, ctx: &egui::Context)"),
    ])


def name_leftovers(root: Path) -> None:
    """Two messages the name pass cannot reach: one follows a "\\n" escape (so the name is not a
    standalone word), the other sits in notices.rs, whose name the licence-file filter (NOTICE*)
    also matches. Before rename(), which changes the name in the translation keys."""
    hx.replace_everywhere(root, CODE, [("\\nLightCraft", "\\nHorix Light")])
    hx.edit(root, "crates/ui-egui/src/panels/notices.rs", [
        ("No graphics processor found: LightCraft renders on the CPU", f"No graphics processor found: {APP_NAME} renders on the CPU"),
    ])


def whats_new(root: Path) -> None:
    """Help › What's New without the sections on what Horix Light leaves out (see agents, updates)."""
    path = root / "docs/whats-new.md"
    text = path.read_text(encoding="utf-8")
    for title in ("### AI agents in the open window\n", "### Skip the update check at startup\n"):
        head, found, rest = text.partition(title)
        if not found or "\n### " not in rest:
            hx.fail(f"docs/whats-new.md: section not found: {title.strip()}")
        text = head + rest[rest.index("\n### ") + 1:]
    path.write_text(text, encoding="utf-8")


def map_agent(root: Path) -> None:
    """The map tile servers' User-Agent names the app and where to find it (OSMF policy): ours."""
    hx.edit(root, "crates/engine/src/map/source.rs", [
        ("(+https://github.com/storytold/lightcraft)", f"(+{hx.DOWNLOADS_PAGE})"),
    ])


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = Path(sys.argv[1]).resolve()
    if not (root / "crates/ui-egui/src/links.rs").is_file() or not (root / "apps/lightcraft").is_dir():
        sys.exit(f"rebrand: {root} is not a LightCraft source tree")
    links(root)
    theme(root)
    web(root)
    updates(root)
    agents(root)
    whats_new(root)
    map_agent(root)
    hx.exe_version(root, "apps/lightcraft/build.rs")
    dropped = drop_branded_translations_json(root)
    name_leftovers(root)
    # docs/whats-new.md is what Help > What's New shows.
    n = hx.rename(root, CODE + [WEB, "docs/whats-new.md"], "LightCraft", APP_NAME)
    icons = hx.replace_icons(root, HERE / "assets/app-icon", "assets/app-icon")
    hx.check_no_upstream_brand(root, CODE + [WEB], allowed=["apps/lightcraft/src/editors.rs"])
    # HORIX AI masks in the browser (patches/50-horix-ai.diff: Object, Subject, Background).
    hx.install_home(root, HERE, (HERE / "VERSION").read_text(encoding="utf-8").strip())
    hx.apply_patches(root, HERE / "patches")
    print(f"rebrand: done ({n} name replacements, {icons} icons, {dropped} old-link translations dropped)")


if __name__ == "__main__":
    main()
