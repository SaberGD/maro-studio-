#!/usr/bin/env python3
"""Rebrand an unpacked FilmCraft source tree as Horix Video (Saber Group).

Usage: python3 -I apps/horix-video/rebrand.py <path-to-filmcraft-source>

Every edit is an exact find/replace that must match, so an upstream change that moves the code
fails loudly here instead of silently shipping the old branding. Run it on a fresh copy of the
source; it is not meant to run twice on the same tree.

What it changes (UI only; licence files stay as the licences require):
  - "FilmCraft" -> "Horix Video" in every user-visible string and translation.
  - The ArtCraft Discord / website / GitHub links -> Saber Group (Facebook, website, WhatsApp) and
    the HORIX download page; the ArtCraft wordmark -> HORIX's.
  - The HORIX falcon app icon (assets/app-icon/) everywhere the app shows or packages its icon.
  - HORIX's own dark theme (hx.UI) on the default Dark theme, with the Vision Amber accent.
  - Arabic (i18n/), which upstream does not ship, and only Arabic and English in the menus.
  - HORIX Home at start instead of the demo project (home/horix_app_home.rs).
  - No update check against upstream's releases: Help > Check for Updates opens the HORIX
    downloads page; updates come from HORIX Launcher.
  - Web page: title, favicon, HORIX loading screen, and an Arabic font in the build.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "horix-common"))
import horix_rebrand as hx  # noqa: E402

APP_NAME = "Horix Video"
# The name on the web loading screen (its status line), as the HORIX family writes it.
LOADER_NAME = "HORIX Video"
PRODUCT_LINE = "THE VIDEO EDITOR"
RUST = ["crates/**/*.rs", "apps/**/*.rs"]
CATALOGS = "crates/ui-egui/src/i18n/*.tsv"
WEB = "apps/filmcraft-web/web/index.html"
UI = "crates/ui-egui/src"
ABOUT = "A professional video editor by Saber Group. Built on open-source software."


def links(root: Path) -> None:
    hx.edit(root, f"{UI}/links.rs", [
        ('pub const DISCORD: &str = "https://discord.gg/artcraft";', f'pub const DISCORD: &str = "{hx.FACEBOOK}";'),
        ('pub const WEBSITE: &str = "https://getartcraft.com";', f'pub const WEBSITE: &str = "{hx.SABER_SITE}";'),
        ('pub const APP_PAGE: &str = "https://getartcraft.com/apps/filmcraft";', f'pub const APP_PAGE: &str = "{hx.DOWNLOADS_PAGE}";'),
        ('pub const GITHUB: &str = "https://github.com/storytold/filmcraft";', f'pub const GITHUB: &str = "{hx.WHATSAPP}";'),
        ('pub const ISSUES: &str = "https://github.com/storytold/filmcraft/issues";', f'pub const ISSUES: &str = "{hx.WHATSAPP}";'),
        ("Looks for a newer FilmCraft release and offers to update.", "Opens the HORIX downloads page."),
        ('        assert_eq!(APP_PAGE, format!("{WEBSITE}/apps/{APP}"));\n'
         '        assert_eq!(GITHUB, format!("https://github.com/storytold/{APP}"));\n', ""),
        ("fn urls_follow_the_artcraft_scheme()", "fn links_are_https_and_have_commands()"),
    ])
    # Labels (UI, its tests and the translation keys alike); before rename(), which changes the name.
    hx.replace_everywhere(root, RUST, [
        ("Join the ArtCraft Discord (discord.gg/artcraft)", "Saber Group Academy on Facebook"),
        ("Join the ArtCraft Discord…", "Saber Group Academy on Facebook…"),
        ("Join the ArtCraft Discord", "Saber Group Academy on Facebook"),
        ("Join us on Discord", "Follow us on Facebook"),
        ("ArtCraft Website", "Saber Group Academy Website"),
        ("FilmCraft on getartcraft.com", "Download the Desktop App (Windows / Mac)"),
        ("FilmCraft on GitHub", "Contact Us: Courses & Services"),
        ("Source code on GitHub", "Contact us on WhatsApp"),
        ("A clean-room, pure-Rust non-linear video editor. Part of the ArtCraft family.", ABOUT),
    ])
    hx.edit(root, f"{UI}/panels/dialogs.rs", [
        ('link(ui, "website", Icon::Globe, "getartcraft.com", links::WEBSITE, false);',
         'link(ui, "website", Icon::Globe, "sabergroupacademy.com", links::WEBSITE, false);'),
        ('link(ui, "github", Icon::Code,', 'link(ui, "github", Icon::Chat,'),
        ('link(ui, "reportIssue", Icon::Code,', 'link(ui, "reportIssue", Icon::Chat,'),
    ])
    # The graphics start-up message (the shared rename does not reach a name right after "\\n").
    hx.edit(root, "apps/filmcraft/src/graphics.rs", [('"\\n\\nFilmCraft {} ({} {})"', '"\\n\\nHorix Video {} ({} {})"')])
    hx.edit(root, f"{UI}/header.rs", [('        let label = "Discord";\n', '        let label = "Saber Group";\n')])
    hx.edit(root, f"{UI}/panels/keyboard.rs", [
        ('pub const HELP_URL: &str = "https://github.com/storytold/filmcraft/tree/main/docs";', f'pub const HELP_URL: &str = "{hx.DOWNLOADS_PAGE}";'),
    ])


def wordmark(root: Path) -> None:
    """The ArtCraft wordmark on Home and About -> HORIX's (assets/brand, tools/make_wordmark.py)."""
    for name in ("horix-wordmark-white.png", "horix-wordmark-ink.png"):
        (root / "docs/brand" / name).write_bytes((HERE / "assets/brand" / name).read_bytes())
    hx.edit(root, f"{UI}/brand.rs", [
        ("docs/brand/artcraft-logo-white.png", "docs/brand/horix-wordmark-white.png"),
        ("docs/brand/artcraft-logo.png", "docs/brand/horix-wordmark-ink.png"),
        ('egui::Id::unique(("artcraft-wordmark", dark))', 'egui::Id::unique(("horix-wordmark", dark))'),
        ('ctx.load_texture("artcraft-wordmark",', 'ctx.load_texture("horix-wordmark",'),
    ])


def theme(root: Path) -> None:
    """HORIX's greys and amber on the default (Dark) theme; clip, label and render-bar colours keep
    their meaning, as in every editor."""
    rel = f"{UI}/theme.rs"
    path = root / rel
    text = path.read_text(encoding="utf-8")
    start = text.index("        let dark = Tokens {")
    end = text.index("        match kind {", start)
    block = text[start:end]
    U = hx.UI
    rgb = lambda v: f"Color32::from_rgb(0x{v >> 16:02x}, 0x{(v >> 8) & 255:02x}, 0x{v & 255:02x})"
    amber_hover = 0xF2AD5F
    for field, old, new in [
        ("header_bg", 0x1D1D1D, U["chrome"]),
        ("panel_bg", 0x1D1D1D, U["card"]),
        ("tab_bg", 0x1D1D1D, U["card"]),
        ("tab_text", 0xB0B0B0, U["text_dim"]),
        ("tab_text_active", 0xD1D1D1, U["text"]),
        ("focus", 0x5794EC, hx.AMBER),
        ("accent", 0x2F6BDF, hx.AMBER),
        ("accent_hover", 0x3F7CE8, amber_hover),
        ("text", 0xD1D1D1, U["text"]),
        ("text_dim", 0xB0B0B0, 0xB4B4BC),
        ("icon", 0xB0B0B0, U["icon"]),
        ("icon_active", 0xD1D1D1, U["text"]),
        ("hover", 0x2C2C2C, U["hover"]),
        ("pressed", 0x4B4B4B, U["pressed"]),
        ("field_bg", 0x0E0E0E, U["canvas"]),
        ("field_border", 0x303030, U["field_border"]),
        ("separator", 0x303030, U["separator"]),
        ("row_alt", 0x212121, 0x1E1E20),
        ("row_selected", 0x333333, U["pressed"]),
        ("hot_text", 0x4096F3, hx.AMBER),
        ("pill_active_bg", 0x3A3A3A, U["pressed"]),
        ("tl_bg", 0x1D1D1D, U["card"]),
        ("tl_track_bg", 0x1D1D1D, U["card"]),
        ("tl_track_bg_alt", 0x1D1D1D, U["card"]),
        ("tl_header_bg", 0x1D1D1D, U["card"]),
        ("tl_ruler_bg", 0x1D1D1D, U["card"]),
        ("playhead", 0x5895EC, hx.AMBER),
        ("track_target", 0x265BC1, 0x8A5A24),
        ("monitor_bg", 0x1D1D1D, U["card"]),
        ("timecode", 0x4096F3, hx.AMBER),
    ]:
        old_line = f"            {field}: {rgb(old)},\n"
        if block.count(old_line) != 1:
            hx.fail(f"{rel}: dark tokens: expected once: {old_line}")
        block = block.replace(old_line, f"            {field}: {rgb(new)},\n")
    path.write_text(text[:start] + block + text[end:], encoding="utf-8")
    # The highlight colour's default is the accent (Settings > Appearance), and keeps the theme as designed.
    hx.edit(root, "crates/engine/src/settings/prefs.rs", [
        ('pub const DEFAULT_HIGHLIGHT: &str = "#2f6bdf";', f'pub const DEFAULT_HIGHLIGHT: &str = "#{hx.AMBER:06x}";'),
    ])
    on_accent(root)
    shared_theme(root)


def shared_theme(root: Path) -> None:
    """The panel frames, their tabs and the shared dialogs are drawn by the Craft framework, from a Craft
    theme of its own, not from Tokens: without one they keep ArtCraft's mid grey and blue. The two dark
    looks take theme/horix.json: Horix Layout's (its colours filled in from hx.UI), in the colour names of
    the older craft-theme this app pins. Light keeps ArtCraft's light greys with a deeper amber."""
    values = {name: f"#{value:06x}" for name, value in hx.UI.items()}
    values |= {"AMBER": f"#{hx.AMBER:06x}", "RED": f"#{hx.RED:06x}"}
    text = (HERE / "theme/horix.json").read_text(encoding="utf-8")
    text = re.sub(r"\$(\w+)", lambda m: values[m.group(1)], text)
    (root / UI / "horix_theme.json").write_text(text, encoding="utf-8")
    hx.edit(root, f"{UI}/framework.rs", [
        ("    let root = RootEnv::new().mode(mode).scale(Scale::new(ctx.zoom_factor()));\n",
         "    let root = RootEnv::new().mode(mode).scale(Scale::new(ctx.zoom_factor()));\n"
         "    let root = match HORIX_THEME.as_ref() {\n"
         "        Some(theme) if app.ui.dark => root.library_theme(Arc::clone(theme)),\n"
         "        _ => root.accent(Some(craft_theme::Rgba::rgb(0xb5, 0x65, 0x1a))),\n"
         "    };\n"),
        ("/// From `raw_input_hook`, before each frame: the app's theme mode",
         "/// The HORIX theme of the shared parts (panel frames, tabs, dialogs), for the dark looks.\n"
         "static HORIX_THEME: LazyLock<Option<Arc<craft_theme::ThemeDef>>> = LazyLock::new(|| {\n"
         '    craft_theme::format::parse(include_bytes!("horix_theme.json"))\n'
         "        .map(|file| Arc::new(file.theme))\n"
         '        .map_err(|errors| log::error!("the HORIX theme: {errors:?}"))\n'
         "        .ok()\n"
         "});\n\n"
         "/// From `raw_input_hook`, before each frame: the app's theme mode"),
    ])
    # A theme file with a mistake must fail the tests, not fall back quietly.
    path = root / UI / "framework.rs"
    code = path.read_text(encoding="utf-8")
    code += ("\n#[cfg(test)]\nmod horix_theme_tests {\n    #[test]\n    fn the_horix_theme_parses() {\n"
             "        assert!(super::HORIX_THEME.is_some());\n    }\n}\n")
    path.write_text(code, encoding="utf-8")


def on_accent(root: Path) -> None:
    """Horus Ink instead of white on amber: white there is too faint to read."""
    ink = f"egui::Color32::from_rgb(0x{hx.INK >> 16:02x}, 0x{(hx.INK >> 8) & 255:02x}, 0x{hx.INK & 255:02x})"
    hx.edit(root, f"{UI}/theme.rs", [
        # Records ArtCraft's greys, which HORIX's colours replace.
        ("    #[test]\n    fn dark_and_medium_keep_existing_audio_and_effect_palettes",
         "    #[test]\n    #[ignore = \"HORIX has its own palette\"]\n    fn dark_and_medium_keep_existing_audio_and_effect_palettes"),
        ("impl Tokens {\n    pub fn for_kind(", f"/// Lettering and icons on the amber accent.\npub const ON_ACCENT: Color32 = {ink.replace('egui::', '')};\n\nimpl Tokens {{\n    pub fn for_kind("),
    ])
    button = re.compile(r"\.color\((?:egui::)?Color32::WHITE\)\)(\s*)\.fill\((app\.tokens|t)\.accent\)")
    n = 0
    for path in hx.files(root, [f"{UI}/panels/**/*.rs"]):
        text = path.read_text(encoding="utf-8")
        new, k = button.subn(r".color(crate::theme::ON_ACCENT))\1.fill(\2.accent)", text)
        if k:
            path.write_text(new, encoding="utf-8")
            n += k
    if n < 8:
        hx.fail(f"accent buttons: expected at least 8, found {n}")
    hx.edit(root, f"{UI}/panels/tools.rs", [
        ("current.icon(), if active { egui::Color32::WHITE } else { t.icon });", "current.icon(), if active { crate::theme::ON_ACCENT } else { t.icon });"),
    ])
    hx.edit(root, f"{UI}/panels/dialogs.rs", [
        ("let fg = if primary { egui::Color32::WHITE } else { t.text };", "let fg = if primary { crate::theme::ON_ACCENT } else { t.text };"),
    ])
    hx.edit(root, f"{UI}/panels/import_mode.rs", [
        ("(if resp.hovered() { t.accent_hover } else { t.accent }, Color32::WHITE)", "(if resp.hovered() { t.accent_hover } else { t.accent }, crate::theme::ON_ACCENT)"),
        # The cards' big icons were a light blue of upstream's.
        ("            Color32::from_rgb(140, 150, 255),\n", "            t.accent,\n"),
        ("use egui::{Align2, Color32, Rect, Sense, pos2, vec2};", "use egui::{Align2, Rect, Sense, pos2, vec2};"),
    ])
    hx.edit(root, f"{UI}/header.rs", [
        ("p.layout_no_wrap(label.to_string(), Tokens::ui(12.0), Color32::WHITE);", "p.layout_no_wrap(label.to_string(), Tokens::ui(12.0), crate::theme::ON_ACCENT);"),
        ("vec2(14.0, 14.0)), Icon::Chat, Color32::WHITE);", "vec2(14.0, 14.0)), Icon::Chat, crate::theme::ON_ACCENT);"),
        ("r.center().y - g.size().y / 2.0), g, Color32::WHITE);", "r.center().y - g.size().y / 2.0), g, crate::theme::ON_ACCENT);"),
    ])


def read_tsv(path: Path) -> dict[tuple[str, str], str]:
    out: dict[tuple[str, str], str] = {}
    for i, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
        if not line.strip() or line.startswith("#"):
            continue
        cols = line.split("\t")
        if len(cols) != 3:
            hx.fail(f"{path.name}:{i}: expected 3 columns")
        out[(cols[0], cols[1])] = cols[2]
    return out


def language_tests(root: Path) -> None:
    """The tests that switch the language, for the two languages offered here."""
    path = root / UI / "i18n/tests.rs"
    text = path.read_text(encoding="utf-8")

    def body(name: str, change) -> None:
        nonlocal text
        a = text.find(f"#[test]\nfn {name}() {{\n")
        b = text.find("\n}\n", a)
        if a < 0 or b < 0:
            hx.fail(f"i18n/tests.rs: {name} not found")
        new = change(text[a:b])
        if new == text[a:b]:
            hx.fail(f"i18n/tests.rs: {name}: nothing to change")
        text = text[:a] + new + text[b:]

    body("chinese_switches_and_persists_or_is_refused_without_a_font",
         lambda t: t.replace("#[test]\n", '#[test]\n#[ignore = "HORIX offers English and Arabic"]\n', 1))
    body("language_commands_switch_and_persist_without_a_document", lambda t: (
        "#[test]\nfn language_commands_switch_and_persist_without_a_document() {\n"
        "    let mut app = App::new(filmcraft_engine::Session::default());\n"
        "    let ctx = egui::Context::default();\n"
        '    switch_and_check(&mut app, &ctx, "arabic", Language::Ar, "ar", "العربية", None);\n'
        '    switch_and_check(&mut app, &ctx, "english", Language::En, "en", "English", Some(("app.language.arabic", "العربية")));\n'
        "    set_current(Language::En);"))
    body("system_language_preference_uses_the_host_languages",
         lambda t: t.replace('"es-ES"', '"ar-EG"').replace("Language::Es", "Language::Ar").replace('"value": "ja"', '"value": "ar"'))
    path.write_text(text, encoding="utf-8")


def arabic(root: Path) -> int:
    """Upstream has no Arabic: its shared catalogue (i18n/ar-upstream.tsv, craft-i18n), HORIX's
    corrections over it (ar-fixes.tsv), then the labels only this build has (ar-horix.tsv)."""
    rows = read_tsv(HERE / "i18n/ar-upstream.tsv")
    fixes = read_tsv(HERE / "i18n/ar-fixes.tsv")
    unknown = [k for k in fixes if k not in rows]
    if unknown:
        hx.fail(f"ar-fixes.tsv: not in ar-upstream.tsv: {unknown[:5]}")
    rows.update(fixes)
    # Labels of links this build replaced.
    rows = {k: v for k, v in rows.items() if not (hx.UPSTREAM_IN_TRANSLATION.search(k[1]) or hx.UPSTREAM_IN_TRANSLATION.search(v))}
    rows.update(read_tsv(HERE / "i18n/ar-horix.tsv"))
    # Adobe's names FilmCraft no longer shows (its own test refuses them): leftovers of the shared catalogue.
    rows = {k: v for k, v in rows.items() if not re.search(r"\b(lumetri|mercury transmit)\b", f"{k[1]} {v}", re.I)}
    # Every phrase another language has: one left out here would show in English in the middle of the Arabic.
    known = {k for path in sorted((root / UI / "i18n").glob("*.tsv")) for k in read_tsv(path)}
    left = sorted(k for k in known if k not in rows and not hx.UPSTREAM_IN_TRANSLATION.search(k[1]))
    if left:
        hx.fail(f"ar-horix.tsv: {len(left)} phrases have no Arabic: {left[:5]}")
    text = "# Arabic interface catalogue: craft-i18n's, with Horix Video's corrections (apps/horix-video/i18n).\n"
    text += "".join(f"{c}\t{en}\t{ar}\n" for (c, en), ar in sorted(rows.items()))
    (root / UI / "i18n/ar.tsv").write_text(text, encoding="utf-8")

    hx.edit(root, f"{UI}/i18n.rs", [
        ("    Sv,\n    Tr,\n}\n", "    Sv,\n    Tr,\n    /// Arabic (Horix Video).\n    Ar,\n}\n"),
        ("static TURKISH: OnceLock<Catalog> = OnceLock::new();\n", "static TURKISH: OnceLock<Catalog> = OnceLock::new();\nstatic ARABIC: OnceLock<Catalog> = OnceLock::new();\n"),
        ("pub const ALL: [Self; 17] = [\n", "pub const ALL: [Self; 18] = [\n"),
        ("        Self::Tr,\n        Self::Bs,\n    ];\n", "        Self::Tr,\n        Self::Bs,\n        Self::Ar,\n    ];\n"
         "\n    /// HORIX is for Arabic and English speakers: only these are offered (Edit > Language, Settings and\n"
         "    /// the system's languages). The other translations stay in the code, hidden: the settings\n"
         "    /// don't save them.\n"
         "    pub fn horix_offered(self) -> bool {\n        matches!(self, Self::En | Self::Ar)\n    }\n"
         "\n    /// [`from_locales`](Self::from_locales) over the offered languages only.\n"
         "    pub fn from_offered_locales(tags: &[String]) -> Self {\n"
         "        let known = |tag: &String| Self::from_locales(std::slice::from_ref(tag));\n"
         "        let english = |tag: &String| tag.get(..2).is_some_and(|p| p.eq_ignore_ascii_case(\"en\"));\n"
         "        tags.iter().find(|tag| known(tag) == Self::Ar || english(tag)).map(known).unwrap_or_default()\n    }\n"),
        ('            Self::Tr => "tr",\n        }\n    }\n\n    pub fn name(', '            Self::Tr => "tr",\n            Self::Ar => "ar",\n        }\n    }\n\n    pub fn name('),
        ('            Self::Tr => "Türkçe",\n', '            Self::Tr => "Türkçe",\n            Self::Ar => "العربية",\n'),
        ('            "tr" => Some(Self::Tr),\n', '            "tr" => Some(Self::Tr),\n            "ar" => Some(Self::Ar),\n'),
        ("const PRIMARY: [(&str, Language); 17] = [\n", "const PRIMARY: [(&str, Language); 18] = [\n"),
        ('            ("tr", Language::Tr),\n', '            ("tr", Language::Tr),\n            ("ar", Language::Ar),\n'),
        ('            Self::Tr => "tr",\n        }\n    }\n\n    /// The language\'s catalog', '            Self::Tr => "tr",\n            Self::Ar => "ar",\n        }\n    }\n\n    /// The language\'s catalog'),
        ('            Self::Tr => Some(TURKISH.get_or_init(|| Catalog::parse(include_str!("i18n/tr.tsv")))),\n',
         '            Self::Tr => Some(TURKISH.get_or_init(|| Catalog::parse(include_str!("i18n/tr.tsv")))),\n'
         '            Self::Ar => Some(ARABIC.get_or_init(|| Catalog::parse(include_str!("i18n/ar.tsv")))),\n'),
    ])
    hx.edit(root, f"{UI}/i18n/tests.rs", [
        ('        Language::Tr => Some(include_str!("tr.tsv")),\n', '        Language::Tr => Some(include_str!("tr.tsv")),\n        Language::Ar => Some(include_str!("ar.tsv")),\n'),
        ('        (Language::Tr, "Türkçe"),\n', '        (Language::Tr, "Türkçe"),\n        (Language::Ar, "العربية"),\n'),
    ])
    language_tests(root)
    hx.edit(root, f"{UI}/app/prefs.rs", [
        ("i18n::Language::from_locales(&self.hooks.system_languages", "i18n::Language::from_offered_locales(&self.hooks.system_languages"),
    ])
    # The menus: Arabic beside English, the others' commands without a place in Edit > Language.
    path = root / UI / "menus.rs"
    text = path.read_text(encoding="utf-8")
    text, n = re.subn(r'(uic!\("app\.language\.(?!english")\w+", "[^"]+", )\["Edit", "Language"\]', r"\1[]", text)
    if n != 16:
        hx.fail(f"menus.rs: expected 16 other languages, found {n}")
    path.write_text(text, encoding="utf-8")
    hx.edit(root, f"{UI}/menus.rs", [
        ('    uic!("app.language.english", "English", ["Edit", "Language"], None),\n',
         '    uic!("app.language.english", "English", ["Edit", "Language"], None),\n'
         '    uic!("app.language.arabic", "العربية", ["Edit", "Language"], None),\n'),
        ('            | "app.language.turkish"\n    ) {', '            | "app.language.turkish"\n            | "app.language.arabic"\n    ) {'),
        ('            "app.language.turkish" => crate::i18n::Language::Tr,\n',
         '            "app.language.turkish" => crate::i18n::Language::Tr,\n            "app.language.arabic" => crate::i18n::Language::Ar,\n'),
        ('            "app.language.turkish" => it.checked = Some(app.ui.language == crate::i18n::Language::Tr),\n',
         '            "app.language.turkish" => it.checked = Some(app.ui.language == crate::i18n::Language::Tr),\n'
         '            "app.language.arabic" => it.checked = Some(app.ui.language == crate::i18n::Language::Ar),\n'),
    ])
    hx.edit(root, "apps/filmcraft/src/native_menu.rs", [
        ('        } else if checked("app.language.turkish") {\n            filmcraft_ui_egui::i18n::Language::Tr\n',
         '        } else if checked("app.language.turkish") {\n            filmcraft_ui_egui::i18n::Language::Tr\n'
         '        } else if checked("app.language.arabic") {\n            filmcraft_ui_egui::i18n::Language::Ar\n'),
    ])
    rel = "crates/engine/src/settings/schema.rs"
    text = (root / rel).read_text(encoding="utf-8")
    head, tail = '                    ("en", "English"),\n', '                    ("ko", "한국어"),\n'
    if text.count(head) != 1 or text.count(tail) != 1:
        hx.fail(f"{rel}: interface languages not found")
    a, b = text.index(head) + len(head), text.index(tail) + len(tail)
    (root / rel).write_text(text[:a] + '                    ("ar", "العربية"),\n' + text[b:], encoding="utf-8")
    # Progress lines are drawn digit by digit, left to right, which shuffles an Arabic sentence: one piece
    # there, in the order the text engine gives it.
    hx.edit(root, f"{UI}/widgets.rs", [
        ("    let cell = ('0'..='9').map(|c| layout(c.to_string()).size().x).fold(0.0, f32::max);\n",
         "    if crate::rtl::has_rtl(text) {\n"
         "        let whole = layout(text.to_string());\n"
         "        let width = whole.size().x;\n"
         "        return (vec![(0.0, whole)], width);\n"
         "    }\n"
         "    let cell = ('0'..='9').map(|c| layout(c.to_string()).size().x).fold(0.0, f32::max);\n"),
    ])
    # The panels' tabs keep their titles until their specs change: a new language changes them.
    hx.edit(root, f"{UI}/dock_ui.rs", [
        ("pub(crate) struct FilmSpecs {\n    timeline_title: Option<String>,\n}",
         "pub(crate) struct FilmSpecs {\n    timeline_title: Option<String>,\n    /// The language the titles are in.\n    language: Option<String>,\n}"),
        ("        if self.dock_specs.timeline_title != timeline_title {\n"
         "            self.dock_specs.edit(|specs| specs.timeline_title = timeline_title);\n        }\n",
         "        let language = Some(self.ui.language.code().to_string());\n"
         "        if self.dock_specs.timeline_title != timeline_title || self.dock_specs.language != language {\n"
         "            self.dock_specs.edit(|specs| {\n"
         "                specs.timeline_title = timeline_title;\n"
         "                specs.language = language;\n"
         "            });\n        }\n"),
    ])
    # The browser has no system fonts to fall back to: its build carries an Arabic face too.
    hx.edit(root, "crates/text/build.rs", [
        ('matches!(family, "BIZ UDPGothic" | "Noto Sans Thai")', 'matches!(family, "BIZ UDPGothic" | "Noto Sans Thai" | "Noto Sans Arabic")'),
    ])
    # Finder is the Mac's: these two show on Windows as well.
    hx.replace_everywhere(root, RUST + [CATALOGS], [
        ("Reveal Project in Finder…", "Show Project in Folder…"),
        ("Reveal in Finder", "Show in Folder"),
    ])
    return len(rows)


def updates(root: Path) -> None:
    """Upstream's updater checks FilmCraft's own releases and can install them over the app: Horix
    Video takes its new versions from HORIX Launcher and the HORIX downloads page instead."""
    hx.edit(root, "apps/filmcraft/src/main.rs", [
        ("        app.set_startup_update_check(session_notice.is_none());\n",
         "        // Horix Video: no check of upstream's releases (Help > Check for Updates opens the HORIX downloads page).\n"
         "        app.set_startup_update_check(false);\n"),
    ])
    hx.edit(root, f"{UI}/menus.rs", [
        ("            let _ = crate::updates_ui::check(app);\n", f'            crate::links::open(app, ctx, "{hx.DOWNLOADS_PAGE}");\n'),
    ])
    hx.edit(root, f"{UI}/updates_ui.rs", [
        ("pub(crate) fn check(app: &mut FilmcraftApp)",
         "#[allow(dead_code)] // Horix Video: Help > Check for Updates opens the HORIX downloads page.\npub(crate) fn check(app: &mut FilmcraftApp)"),
    ])


def start_empty(root: Path) -> None:
    """HORIX Home is the first screen, over an empty project: the demo project opens from its card
    (or `?demo` in the browser), not by itself."""
    hx.edit(root, "apps/filmcraft-web/src/lib.rs", [
        ('let demo = !in_host_mode && !query_flag("empty");', 'let demo = !in_host_mode && query_flag("demo");'),
    ])


def web(root: Path) -> None:
    icons = HERE / "assets/app-icon"
    (root / "apps/filmcraft-web/web/favicon.png").write_bytes((icons / "icon-128.png").read_bytes())
    # HORIX's loading screen (horix_rebrand.horix_loader), with this app's badge beside the logo.
    # Upstream's page never removes #loading by itself: the app's own page script does (below).
    loading, loader_css, loader_script = hx.horix_loader(
        LOADER_NAME, PRODUCT_LINE, box="loading", stalled="hx_stalled", status="status", badge=hx.icon_badge(HERE))
    hx.edit(root, WEB, [
        ('<link rel="icon" href="favicon.png" type="image/png">', f'<link rel="icon" href="{hx.favicon_data_uri(icons)}">'),
        ("background: #1b1c1f; }", "background: #0E0E0F; }"),
        ("      position: absolute; inset: 0; display: flex; flex-direction: column; gap: 14px;\n"
         "      align-items: center; justify-content: center; color: #c9c9cc;\n",
         "      position: absolute; inset: 0; display: flex; flex-direction: column;\n"
         "      align-items: center; justify-content: center; color: #96969E; background-color: #0E0E0F;\n"),
        ("    #loading img { width: 56px; height: 56px; }\n", ""),
        ("background: #3b6fe0; color: #fff; cursor: pointer; }\n", "background: #EA993F; color: #141314; cursor: pointer; }\n" + loader_css),
        ('<div id="loading"><img src="favicon.png" alt=""><div id="status">Loading FilmCraft…</div></div>',
         f'<div id="loading">\n    {loading}\n  </div>\n' + loader_script.rstrip("\n")),
        # A string: the loading screen counts the download by the address fetch is given.
        ('new URL("filmcraft_web_bg.wasm" + v, location.href) });', 'new URL("filmcraft_web_bg.wasm" + v, location.href).href });'),
    ])


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = Path(sys.argv[1]).resolve()
    if not (root / UI / "links.rs").is_file() or not (root / "apps/filmcraft").is_dir():
        sys.exit(f"rebrand: {root} is not a FilmCraft source tree")
    links(root)
    wordmark(root)
    theme(root)
    dropped = hx.drop_branded_translations_tsv(root, CATALOGS)
    phrases = arabic(root)
    updates(root)
    start_empty(root)
    web(root)
    hx.exe_version(root, "apps/filmcraft/build.rs")
    n = hx.rename(root, RUST + [CATALOGS, WEB], "FilmCraft", APP_NAME)
    icons = hx.replace_icons(root, HERE / "assets/app-icon", "assets/app-icon")
    hx.check_no_upstream_brand(root, RUST + [WEB], allowed=[])
    hx.install_home(root, HERE, (HERE / "VERSION").read_text(encoding="utf-8").strip())
    hx.apply_patches(root, HERE / "patches")
    print(f"rebrand: done ({n} name replacements, {icons} icons, {phrases} Arabic phrases, {dropped} old-link translations dropped)")


if __name__ == "__main__":
    main()
