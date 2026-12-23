#!/usr/bin/env python3
"""Rebrand an unpacked VectorCraft source tree as Horix Vectors (Saber Group).

Usage: python3 -I apps/horix-vectors/rebrand.py <path-to-vectorcraft-source>

Every edit is an exact find/replace that must match, so an upstream change that moves the code
fails loudly here instead of silently shipping the old branding. Run it on a fresh copy of the
source; it is not meant to run twice on the same tree.

What it changes (UI only; licence files stay as the licences require):
  - "VectorCraft" -> "Horix Vectors" in every user-visible string and translation.
  - The ArtCraft Discord / website / GitHub links -> Saber Group (Facebook, website, WhatsApp) and
    the HORIX download page.
  - The HORIX falcon app icon (apps/horix-vectors/assets/app-icon/) everywhere the app shows or
    packages its icon.
  - HORIX colours: Horus Ink greys, Vision Amber for what is on, Horix Red for primary buttons;
    the darkest interface brightness and the Modern colour scheme (HORIX's) are the default.
  - Fonts: always compiled into the program (upstream moved them to a folder beside it in 0.27).
  - No update check against upstream's releases, and no link through ArtCraft Launcher's AI switch.
  - Web page: title, favicon, HORIX loading screen.
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "horix-common"))
import horix_rebrand as hx  # noqa: E402

APP_NAME = "Horix Vectors"
# The name on the web loading screen (its status line), as the HORIX family writes it.
LOADER_NAME = "HORIX Vectors"
PRODUCT_LINE = "THE VECTOR STUDIO"
CODE = ["crates/**/*.rs", "apps/**/*.rs", "crates/ui-egui/src/i18n/*.tsv"]
WEB = "apps/vectorcraft-web/index.html"


def links(root: Path) -> None:
    # Labels first: they contain the old product name, which rename() changes afterwards.
    hx.replace_everywhere(root, CODE, [
        ('"https://getartcraft.com/apps/vectorcraft"', f'"{hx.DOWNLOADS_PAGE}"'),
        ('"https://github.com/storytold/vectorcraft"', f'"{hx.WHATSAPP}"'),
        ('"https://discord.gg/artcraft"', f'"{hx.FACEBOOK}"'),
        ('"https://getartcraft.com"', f'"{hx.SABER_SITE}"'),
        ("VectorCraft on getartcraft.com", "Download the Desktop App (Windows / Mac)"),
        ("VectorCraft on GitHub", "Contact Us: Courses & Services"),
        ("Join Our Discord", "Saber Group Academy on Facebook"),
        ("ArtCraft Website", "Saber Group Academy Website"),
        ("ArtCraft website", "Saber Group Academy website"),
        ("Join our Discord", "Saber Group Academy"),
    ])
    edit = hx.edit
    edit(root, "crates/engine/src/cmd/help.rs", [
        ('    format!("{WEBSITE_URL}/apps/{APP_ID}")', f'    "{hx.DOWNLOADS_PAGE}".to_string()'),
        ('    format!("https://github.com/storytold/{APP_ID}")', f'    "{hx.WHATSAPP}".to_string()'),
        ("the ArtCraft community Discord", "Saber Group Academy on Facebook"),
        ("source code, issues and releases", "WhatsApp: courses and services"),
    ])
    # The Discord button becomes the Saber Group button, its icon in Horix Red.
    edit(root, "crates/ui-egui/src/community.rs", [
        ("const DISCORD: Color32 = Color32::from_rgb(0x58, 0x65, 0xF2);", "const DISCORD: Color32 = Color32::from_rgb(0xD6, 0x3C, 0x32);"),
        ('Button::new(tl!("Discord")).icon(icon).tooltip(tl!("Join the ArtCraft community on Discord (discord.gg/artcraft)"))',
         'Button::new(tl!("Saber Group")).icon(icon).tooltip(tl!("Saber Group Academy on Facebook"))'),
        ('(tl!("Source code on GitHub"), url("github"))', '(tl!("Contact us on WhatsApp"), url("github"))'),
        ('"Source code on GitHub"]);', '"Contact us on WhatsApp"]);'),
    ])
    # The buttons the app bar gives up on narrow windows, by their labels (0.27: chrome/tests.rs).
    hx.replace_everywhere(root, ["crates/ui-egui/src/chrome/tests.rs"], [
        ('let controls = ["Discord", "Search commands", "Choose a workspace"];', 'let controls = ["Saber Group", "Search commands", "Choose a workspace"];'),
    ])
    # Help > About: the framework's About dialog since 0.27 (credits.rs, its "built with" text).
    edit(root, "crates/ui-egui/src/credits.rs", [
        ('tl!("Part of ArtCraft. MIT OR Apache-2.0. Fonts:', 'tl!("By Saber Group. Built on open-source software (MIT OR Apache-2.0). Fonts:'),
    ])
    # The message shown when no graphics adapter starts pointed at upstream's developer guide.
    edit(root, "apps/vectorcraft/src/gpu.rs", [
        ('"to choose a graphics adapter, see https://github.com/storytold/vectorcraft/blob/main/docs/development.md#desktop-graphics-processor"',
         f'"to choose a graphics adapter, set WGPU_ADAPTER_NAME to part of its name; for help see {hx.SABER_SITE}"'),
    ])
    # Edit Original's image editor: HORIX (HORIX PS), found first where its disk image installs it.
    # The PhotoCraft places upstream looks in stay as they are, for people who have both.
    edit(root, "crates/ui-egui/src/original_editor.rs", [
        ('unwrap_or_else(|| "PhotoCraft".into())', 'unwrap_or_else(|| "HORIX PS".into())'),
        ('Button::new("PhotoCraft").enabled(enabled)', 'Button::new("HORIX PS").enabled(enabled)'),
    ])
    edit(root, "crates/ui-egui/src/prefs_dialog/model.rs", [('"Edit Original with PhotoCraft"', '"Edit Original with HORIX PS"')])
    hx.replace_everywhere(root, ["crates/ui-egui/src/prefs_dialog/descriptions.rs", "crates/ui-egui/src/i18n/*.tsv"], [
        ("a linked raster image opens in PhotoCraft where it is installed.", "a linked raster image opens in HORIX PS where it is installed."),
    ])
    edit(root, "apps/vectorcraft/src/host_services.rs", [
        ('let mut v = vec![std::path::PathBuf::from("/Applications/PhotoCraft.app")];',
         'let mut v = vec![std::path::PathBuf::from("/Applications/HORIX.app")];\n'
         '        v.extend(home.map(|h| h.join("Applications/HORIX.app")));\n'
         '        v.push(std::path::PathBuf::from("/Applications/PhotoCraft.app"));'),
        ('.as_deref(), Some("/Applications/PhotoCraft.app"));', '.as_deref(), Some("/Applications/HORIX.app"));'),
    ])


# The interface colours of 0.27's theme files (craft-libs' craft-design-theme JSON), for the four
# brightness levels: Dark and Light are one file, the two medium ones another, as upstream's
# "VectorCraft Modern" pair. The dark greys are HORIX's own (hx.UI), so the family looks like one
# program; the light greys are upstream's with HORIX's accents.
def theme_file(ident: str, name: str, dark: dict[str, str], light: dict[str, str]) -> str:
    red, amber = f"#{hx.RED:06x}", f"#{hx.AMBER:06x}"
    caption = {"caption.close_hover": "#c42b1c", "caption.close_text": "#ffffff", "overlay.cursor": "#ffffff"}
    primary = {"surface.primary": red, "text.on_primary": "#ffffff"}
    return json.dumps({
        "schema": "craft-design-theme", "schema_version": 1, "id": ident, "name": name, "version": 1,
        "variants": "both", "contrast_intent": "standard",
        "seeds": {"accent": amber, "neutral": dark["surface.panel"],
                  "status": {"bad": "#e34850", "good": "#45af63", "info": "#8a8a94", "warn": "#f0a330"}},
        "dark": {**dark, **caption, **primary, "accent.indicator": amber, "state.text_selection": f"{amber}8c"},
        "light": {**light, **caption, **primary, "seeds": {"accent": "#b5651a", "neutral": light["surface.panel"]},
                  "accent.indicator": "#b5651a", "state.text_selection": "#b5651a8c"},
    }, indent=2) + "\n"


def css(name: str) -> str:
    return f"#{hx.UI[name]:06x}"


def theme(root: Path) -> None:
    """The HORIX palette. 0.27 draws with the shared Craft framework: its theme files hold the
    greys, and Accent Color the seed of what is on. HORIX's two theme files take the place of
    upstream's Modern pair; Classic and the other accents stay as they are."""
    rel = "crates/ui-egui/src/theme.rs"
    dark = {
        "surface.background": css("chrome"), "surface.panel": css("card"), "surface.page": css("dock"), "surface.sunken": css("field"),
        "surface.control": css("field"), "surface.canvas": css("canvas"),
        # Toasts: the framework's own inverse surface (light on dark) leaves their muted text unreadable.
        "surface.inverse": "#2b2b2f", "text.on_inverse": css("text"),
        "line.control_edge": css("field_border"), "line.button_edge": css("field_border"), "line.border": css("edge"),
        "line.divider": css("separator"), "line.grip": css("text_faint"),
        "state.hover": css("hover"), "state.pressed": css("pressed"), "state.selected": css("selected"),
        "text.normal": css("text"), "text.muted": css("icon"), "text.faint": css("text_dim"), "text.disabled": css("text_faint"),
    }
    # Medium Dark (Charcoal upstream): Graphite panels.
    medium_dark = {
        "surface.background": "#1a1818", "surface.panel": "#2a2727", "surface.page": "#221f1f", "surface.sunken": "#191717",
        "surface.control": "#3d3838", "surface.canvas": "#1d1b1b",
        "surface.inverse": "#3d3838", "text.on_inverse": "#f3efe8",
        "line.control_edge": "#464040", "line.button_edge": "#625a5a", "line.border": "#111010",
        "line.divider": "#383333", "line.grip": "#6a6460",
        "state.hover": "#3a3535", "state.pressed": "#433d3d", "state.selected": "#4a3420",
        "text.normal": "#f3efe8", "text.muted": "#d6d0c8", "text.faint": "#b5aea6", "text.disabled": "#6a6460",
    }
    light = {
        "surface.background": "#e6e9ee", "surface.panel": "#f3f5f8", "surface.page": "#e9ecf1", "surface.sunken": "#ffffff",
        "surface.control": "#e3e7ed", "surface.canvas": "#d4d9e0",
        "surface.inverse": "#ffffff", "text.on_inverse": "#1b1f27",
        "line.control_edge": "#c3c9d3", "line.button_edge": "#a4abb8", "line.border": "#d0d5dd",
        "line.divider": "#dde1e8", "line.grip": "#9aa1ad",
        "state.hover": "#e3e7ed", "state.pressed": "#ecd9c6", "state.selected": "#f0e0d0",
        "text.normal": "#1b1f27", "text.muted": "#464c58", "text.faint": "#545b68", "text.disabled": "#9aa1ad",
    }
    medium_light = {
        "surface.background": "#c4cad4", "surface.panel": "#d3d8e0", "surface.page": "#c9cfd8", "surface.sunken": "#e9ecf1",
        "surface.control": "#c9d0da", "surface.canvas": "#b9c0cb",
        "surface.inverse": "#ffffff", "text.on_inverse": "#1b1f27",
        "line.control_edge": "#9aa2b0", "line.button_edge": "#8a93a2", "line.border": "#a9b0bc",
        "line.divider": "#bcc3ce", "line.grip": "#7d8594",
        "state.hover": "#c5ccd6", "state.pressed": "#dcc4ac", "state.selected": "#dfcab5",
        "text.normal": "#1b1f27", "text.muted": "#383d49", "text.faint": "#474c56", "text.disabled": "#7d8594",
    }
    (root / "crates/ui-egui/src/theme").mkdir(exist_ok=True)
    for stem, ident, name, d, l in [
        ("horix", "horix.vectors", "HORIX", dark, light),
        ("horix-medium", "horix.vectors-medium", "HORIX Medium", medium_dark, medium_light),
    ]:
        (root / f"crates/ui-egui/src/theme/{stem}.json").write_text(theme_file(ident, name, d, l), encoding="utf-8")
    hx.edit(root, rel, [
        ("(Accent::Coral, true) => 0xf06a52,", f"(Accent::Coral, true) => {hx.hexrgb(hx.AMBER)},"),
        ("(Accent::Coral, false) => 0xd9472f,", "(Accent::Coral, false) => 0xb5651a,"),
        ('Brightness::Dark | Brightness::Light => "craft.vectorcraft-modern",', 'Brightness::Dark | Brightness::Light => "horix.vectors",'),
        ('Brightness::MediumDark | Brightness::MediumLight => "craft.vectorcraft-modern-medium",',
         'Brightness::MediumDark | Brightness::MediumLight => "horix.vectors-medium",'),
        ("/// The app's sizes over the framework's size sets (`sizes.json`)",
         "/// HORIX's own theme files (rebrand.py writes them), which the framework's built-in list does not have: `None` for a\n"
         "/// built-in theme.\n"
         "pub fn horix_theme(id: &ThemeId) -> Option<Arc<craft::theme::ThemeDef>> {\n"
         "    static FILES: LazyLock<Vec<Arc<craft::theme::ThemeDef>>> = LazyLock::new(|| {\n"
         '        [include_bytes!("theme/horix.json").as_slice(), include_bytes!("theme/horix-medium.json").as_slice()]\n'
         "            .into_iter()\n"
         "            .filter_map(|bytes| craft::theme::format::parse(bytes).map_err(|e| log::error!(\"HORIX theme: {e}\")).ok())\n"
         "            .map(|file| Arc::new(file.theme))\n"
         "            .collect()\n"
         "    });\n"
         "    FILES.iter().find(|def| def.id == *id).cloned()\n"
         "}\n\n"
         "/// The app's sizes over the framework's size sets (`sizes.json`)"),
        # Sharp corners, as HORIX's: controls, cards and menus, windows.
        ('        "radius.control": 5,\n        "radius.surface": 8,\n        "radius.window": 10,',
         '        "radius.control": 4,\n        "radius.surface": 4,\n        "radius.window": 6,'),
        ("5-point control corners, 8-point menus and 10-point windows", "4-point control corners, 4-point menus and 6-point windows"),
        # Darkest level by default, as in HORIX, and the scheme with HORIX's colours.
        ("    Dark,\n    #[default]\n    MediumDark,", "    #[default]\n    Dark,\n    MediumDark,"),
        ("pub enum Scheme {\n    Modern,\n    #[default]\n    Classic,\n}", "pub enum Scheme {\n    #[default]\n    Modern,\n    Classic,\n}"),
        ("Modern (slate greys and the chosen accent) or Classic (the\n/// default: neutral greys and a blue accent).",
         "Modern (the default: HORIX's\n/// greys and the chosen accent) or Classic (neutral greys and a blue accent)."),
        ("Coral, the\n/// default, is the app icon's.", "Coral (HORIX's Vision Amber\n/// in this build), the default, is the app icon's."),
    ])
    hx.edit(root, "crates/ui-egui/src/app.rs", [
        ("    let mut root = RootEnv::new().theme(theme).mode(mode)",
         "    let root = match theme::horix_theme(&theme) {\n"
         "        Some(def) => RootEnv::new().library_theme(def),\n"
         "        None => RootEnv::new().theme(theme),\n"
         "    };\n"
         "    let mut root = root.mode(mode)"),
    ])
    hx.edit(root, "crates/ui-egui/src/state.rs", [("            brightness: Brightness::MediumDark,", "            brightness: Brightness::Dark,")])
    hx.edit(root, "crates/engine/src/prefs.rs", [
        ('            ui_brightness: s("mediumDark"),', '            ui_brightness: s("dark"),'),
        ('            ui_color_scheme: s("classic"),', '            ui_color_scheme: s("modern"),'),
    ])
    hx.replace_everywhere(root, ["crates/engine/src/cmd/prefscmds.rs"], [('("coral", "Coral")', '("coral", "HORIX")')])


def web(root: Path) -> None:
    icons = HERE / "assets/app-icon"
    # HORIX's loading screen (horix_rebrand.horix_loader), with this app's badge beside the logo.
    loading, loader_css, loader_script = hx.horix_loader(
        LOADER_NAME, PRODUCT_LINE, box="vectorcraft_loading", stalled="vectorcraft_stalled", status="horix_loading_text", badge=hx.icon_badge(HERE))
    hx.edit(root, WEB, [
        ('<meta name="theme-color" content="#262626">', '<meta name="theme-color" content="#141314">'),
        ("<title>VectorCraft</title>", f'<title>{APP_NAME}</title>\n  <link rel="icon" href="{hx.favicon_data_uri(icons)}">'),
        ("background: #262626;", "background: #0E0E0F;"),
        ("color: #b8b8b8; font: 14px system-ui, sans-serif; pointer-events: none; }",
         "color: #96969E; font: 14px system-ui, sans-serif; pointer-events: none; background: #0E0E0F; }\n" + loader_css),
        ('<div id="vectorcraft_loading">Loading VectorCraft&hellip;</div>', f'<div id="vectorcraft_loading">\n    {loading}\n  </div>'),
        ("</body>", loader_script + "</body>"),
    ])
    # The app writes the translated loading text into the page: into the status line, so the logo
    # stays; the whole loader is still removed once the app runs.
    hx.edit(root, "apps/vectorcraft-web/src/web.rs", [
        ("    if let Some(el) = element(LOADING_ID) {\n        el.set_text_content(",
         '    if let Some(el) = element("horix_loading_text") {\n        el.set_text_content('),
    ])


# The browser build's profile. Upstream's release profile (opt-level 3 over 16 units since 0.27) makes a
# 227 MB wasm, and its wasm-opt step needs more memory than a CI runner has. As HORIX's own `wasm-release`:
# size first, with the code that draws and works on pixels kept fast.
WEB_PROFILE = """[profile.web-release]
inherits = "release"
opt-level = "s"
lto = "thin"
codegen-units = 16
strip = "debuginfo"
""" + "".join(f"""
[profile.web-release.package.{name}]
opt-level = 3
""" for name in ("vectorcraft-render", "vectorcraft-effects", "vectorcraft-color", "tiny-skia", "vello_common",
                 "vello_cpu", "fearless_simd", "kurbo", "linesweeper", "moxcms"))


def web_profile(root: Path) -> None:
    """Build the wasm of the app and of its plug-in worker with [`WEB_PROFILE`]."""
    hx.edit(root, "Cargo.toml", [("[profile.release]\n", WEB_PROFILE + "\n[profile.release]\n")])
    hx.edit(root, WEB, [
        ('data-bin="vectorcraft-web" data-wasm-opt', 'data-bin="vectorcraft-web" data-cargo-profile="web-release" data-wasm-opt'),
        ('data-type="worker" data-loader-shim data-wasm-opt',
         'data-type="worker" data-loader-shim data-cargo-profile="web-release" data-wasm-opt'),
    ])


def web_prefs(root: Path) -> None:
    """Preferences in the browser: upstream's web build keeps none, so Brightness (and every other
    preference) went back to the default on the next visit. They now live in localStorage, read at
    start and written whenever they change, as the desktop app keeps its preferences file."""
    # (vectorcraft-web depends on serde_json itself since 0.14, for `window.vectorcraft`.)
    hx.edit(root, "apps/vectorcraft-web/src/web.rs", [
        ("                        VectorcraftApp::new(Session::new(), services).with_control(control_rx)\n",
         "                        let mut app = VectorcraftApp::new(Session::new(), services).with_control(control_rx);\n"
         "                        restore_prefs(&mut app);\n                        app\n"),
        ("                Ok(Box::new(WebShell { app: Some(app), host, canvas: page, loss, dropped: FileDrops::default() }))",
         "                let saved_prefs = app.session.prefs.clone();\n"
         "                Ok(Box::new(WebShell { app: Some(app), host, canvas: page, loss, dropped: FileDrops::default(), saved_prefs }))"),
        ("    canvas: web_sys::HtmlCanvasElement,\n    loss: GraphicsLoss,\n    dropped: FileDrops,\n}\n",
         "    canvas: web_sys::HtmlCanvasElement,\n    loss: GraphicsLoss,\n    dropped: FileDrops,\n"
         "    /// The preferences last written to the browser's storage.\n    saved_prefs: vectorcraft_engine::Prefs,\n}\n"),
        ("        app.tick(ctx);\n        embed::logic(ctx, || app.close_decision());\n",
         "        app.tick(ctx);\n        embed::logic(ctx, || app.close_decision());\n"
         "        if app.session.prefs != self.saved_prefs {\n"
         "            self.saved_prefs = app.session.prefs.clone();\n"
         "            if let Ok(s) = local_storage() {\n"
         "                // Best effort, as the desktop preferences file: a full or blocked storage keeps the old copy.\n"
         "                let _ = s.set_item(PREFS_KEY, &app.session.prefs.to_json().to_string());\n"
         "            }\n        }\n"),
        ('const RECOVERY_PREFIX: &str = "vectorcraft-recovery/";\n',
         'const RECOVERY_PREFIX: &str = "vectorcraft-recovery/";\n'
         'const PREFS_KEY: &str = "horix-vectors/prefs";\n\n'
         "/// The preferences saved by an earlier visit, applied the way the desktop app applies its file.\n"
         "fn restore_prefs(app: &mut VectorcraftApp) {\n"
         "    let saved = local_storage().ok().and_then(|s| s.get_item(PREFS_KEY).ok().flatten());\n"
         "    if let Some(prefs) = saved.and_then(|t| serde_json::from_str::<serde_json::Value>(&t).ok()) {\n"
         "        app.ui.engine_prefs = prefs;\n"
         "        vectorcraft_ui_egui::prefs_dialog::restore(app);\n"
         "    }\n}\n"),
    ])


def updates(root: Path) -> None:
    """Upstream's updater (craft-update, 0.17+) checks VectorCraft's own releases and can install
    them over the app: Horix Vectors takes its new versions from the HORIX downloads page instead.
    No check at start (0.27 has no setting for it to hide), and Help > Check for Updates opens the
    downloads page."""
    hx.edit(root, "apps/vectorcraft/src/main.rs", [
        ("                app.set_startup_update_check(!nightly);\n",
         "                // Horix Vectors: no check of upstream's releases (Help > Check for Updates opens the HORIX downloads page).\n"
         "                app.set_startup_update_check(false);\n"),
    ])
    hx.edit(root, "crates/ui-egui/src/menus/run.rs", [
        ('        "help.checkForUpdates" => crate::updates_ui::check(app),\n',
         '        "help.checkForUpdates" => {\n'
         f'            app.open_url("{hx.DOWNLOADS_PAGE}");\n'
         "            Ok(Value::Null)\n        }\n"),
    ])
    hx.edit(root, "crates/ui-egui/src/updates_ui.rs", [
        ("pub(crate) fn check(app: &mut VectorcraftApp)",
         "#[allow(dead_code)] // Horix Vectors: Help > Check for Updates opens the HORIX downloads page.\npub(crate) fn check(app: &mut VectorcraftApp)"),
        ("VectorCraft Nightly's updates come from ArtCraft Launcher.", "New versions come from the HORIX downloads page."),
    ])


def agents(root: Path) -> None:
    """AI agents in the open window (0.27) answer to ArtCraft Launcher's switch or to a page of
    Preferences whose instructions run vectorcraft-cli; HORIX ships neither. Without the link the
    window shows no AI Integrations page. `--control` works as before."""
    hx.edit(root, "apps/vectorcraft/src/main.rs", [
        ("                if !nightly\n                    && prefs_enabled()\n"
         "                    && let Some(agents) = agents_link(&cc.egui_ctx, control_port, control_server.as_ref())\n"
         "                {\n                    app = app.with_agents(agents);\n                }\n",
         "                // Horix Vectors: no agent link through ArtCraft Launcher's switch.\n"),
        ("fn agents_link(", "#[allow(dead_code)] // Horix Vectors: not started (see where the window is built).\nfn agents_link("),
    ])


def fonts(root: Path) -> None:
    """0.27 reads the bundled typefaces from a `fonts` folder beside the program and starts without
    them (a warning in the log, other letterforms) when the folder is missing. HORIX's packages,
    HORIX Launcher's updates and HORIX One are one executable, so every desktop build compiles the
    faces in, as upstream's own nightly builds do with VECTORCRAFT_EMBED_FONTS=1. It is the default
    here rather than a variable each build has to remember; =0 gives upstream's folder build."""
    hx.edit(root, "crates/text/build.rs", [
        ('let embed_all = !wasm && std::env::var_os(font_folder::EMBED_VAR).is_some_and(|v| v == "1");',
         'let embed_all = !wasm && std::env::var_os(font_folder::EMBED_VAR).is_none_or(|v| v != "0"); // Horix Vectors: the default'),
    ])


# Arabic for the labels HORIX changed: 0.27 ships an Arabic interface, whose lines for these named
# upstream's Discord and website.
ARABIC = {
    "Saber Group": "صابر جروب",
    "Saber Group Academy": "أكاديمية صابر جروب",
    "Saber Group Academy on Facebook": "أكاديمية صابر جروب على فيسبوك",
    "Saber Group Academy Website": "موقع أكاديمية صابر جروب",
    "Saber Group Academy website": "موقع أكاديمية صابر جروب",
    "Download the Desktop App (Windows / Mac)": "تنزيل تطبيق سطح المكتب (ويندوز / ماك)",
    "Contact Us: Courses & Services": "تواصل معنا: الكورسات والخدمات",
    "Contact us on WhatsApp": "تواصل معنا على واتساب",
    "New versions come from the HORIX downloads page.": "تأتي الإصدارات الجديدة من صفحة تنزيلات HORIX.",
    "By Saber Group. Built on open-source software (MIT OR Apache-2.0). Fonts: Source Sans 3, Inter, JetBrains Mono (OFL). Icons: Lucide (ISC) + Horix Vectors.":
        "من صابر جروب. مبني على برمجيات مفتوحة المصدر (MIT OR Apache-2.0). الخطوط: Source Sans 3، Inter، JetBrains Mono (OFL). الأيقونات: Lucide (ISC) + Horix Vectors.",
    "Edit Original with HORIX PS": "تحرير الأصل باستخدام HORIX PS",
}


def arabic(root: Path) -> None:
    path = root / "crates/ui-egui/src/i18n/ar.tsv"
    # A line is: context TAB English TAB Arabic, with an empty context for a plain label.
    lines = [l for l in path.read_text(encoding="utf-8").rstrip("\n").split("\n") if not (l.startswith("\t") and l.split("\t")[1] in ARABIC)]
    # Edit Original's note names HORIX PS (links above changed its English).
    lines = [l.replace("PhotoCraft", "HORIX PS") if "\tEdit Original opens a linked file" in l else l for l in lines]
    lines += [f"\t{en}\t{ar}" for en, ar in ARABIC.items()]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = Path(sys.argv[1]).resolve()
    if not (root / "crates/ui-egui/src/community.rs").is_file():
        sys.exit(f"rebrand: {root} is not a VectorCraft source tree")
    links(root)
    theme(root)
    web(root)
    web_profile(root)
    web_prefs(root)
    updates(root)
    agents(root)
    fonts(root)
    hx.exe_version(root, "apps/vectorcraft/build.rs")
    dropped = hx.drop_branded_translations_tsv(root, "crates/ui-egui/src/i18n/*.tsv")
    n = hx.rename(root, CODE + [WEB], "VectorCraft", APP_NAME)
    arabic(root)
    icons = hx.replace_icons(root, HERE / "assets/app-icon", "assets/app-icon")
    hx.check_no_upstream_brand(root, CODE + [WEB], allowed=["crates/text/"])
    # HORIX Home, the start screen the family shares (patches/80-horix-home.diff shows it).
    hx.install_home(root, HERE, (HERE / "VERSION").read_text(encoding="utf-8").strip())
    hx.apply_patches(root, HERE / "patches")
    print(f"rebrand: done ({n} name replacements, {icons} icons, {dropped} old-link translations dropped)")


if __name__ == "__main__":
    main()
