#!/usr/bin/env python3
"""Rebrand an unpacked PhotoCraft source tree as HORIX (Saber Group).

Usage: python3 -I rebrand.py <path-to-photocraft-source>

Every edit is an exact find/replace that must match, so an upstream change that moves the code
fails loudly here instead of silently shipping the old branding. Re-run on a fresh copy of the
source; the script is not meant to run twice on the same tree.

What it changes (UI only; licence files are kept as the licences require):
  - App name "PhotoCraft" -> "HORIX" in every user-visible string and translation.
  - Removes the ArtCraft Discord, website and GitHub links; Help/start-screen links go to Saber.
  - HORIX logo (apps/sg-ps/brand/) on the start screen, About dialog, loading screen and browser tab.
  - HORIX colour theme as the default theme (Horus Ink, Graphite, Horix Red, Vision Amber).
  - Select Subject: spatial prior around the salient mass (see segeval/), fewer leaks into busy
    backgrounds.
  - Web build output renamed to sg-ps-*.js / sg-ps-*_bg.wasm.
  - No upstream update checks on the desktop (HORIX Launcher updates HORIX).
"""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

APP_NAME = "HORIX"
SABER_SITE = "https://sabergroupacademy.com"
APP_SITE = "https://horix.live"
DOWNLOADS_PAGE = "https://horix.si/"
FACEBOOK = "https://www.facebook.com/sabergroup.academy/"
INSTAGRAM = "https://www.instagram.com/sabergroup.academy"
TELEGRAM = "https://t.me/SABERGROUPEG"
# WhatsApp with a ready message: "Hello, I am coming from HORIX and want to know about the courses and services".
WHATSAPP = ("https://wa.me/201040784390?text=%D9%85%D8%B1%D8%AD%D8%A8%D9%8B%D8%A7%D8%8C%20%D8%AC%D8%A7%D9%8A%20%D9%85%D9%86%20"
            "HORIX%20%D9%88%D8%B9%D8%A7%D9%8A%D8%B2%20%D8%A3%D8%B9%D8%B1%D9%81%20%D8%B9%D9%86%20%D8%A7%D9%84%D9%83%D9%88%D8%B1%D8%B3%D8%A7%D8%AA%20"
            "%D9%88%D8%A7%D9%84%D8%AE%D8%AF%D9%85%D8%A7%D8%AA")
HERE = Path(__file__).resolve().parent


def edit(root: Path, rel: str, pairs: list[tuple[str, str]]) -> None:
    path = root / rel
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in text:
            sys.exit(f"rebrand: {rel}: expected text not found:\n{old}")
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


def remove_block(root: Path, rel: str, start: str, end: str) -> None:
    """Remove from the line containing `start` through the first following line equal to `end`."""
    path = root / rel
    lines = path.read_text(encoding="utf-8").split("\n")
    i = next((k for k, l in enumerate(lines) if start in l), None)
    if i is None:
        sys.exit(f"rebrand: {rel}: block start not found: {start}")
    j = next((k for k in range(i, len(lines)) if lines[k] == end), None)
    if j is None:
        sys.exit(f"rebrand: {rel}: block end not found after {start}")
    del lines[i : j + 1]
    path.write_text("\n".join(lines), encoding="utf-8")


DESKTOP_BUTTONS = """/// HORIX: Lucide "monitor-down" (ISC), white, tinted where it is drawn.
const DOWNLOAD_ICON: &[u8] = br##"<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 13V7"/><path d="m15 10-3 3-3-3"/><rect width="20" height="14" x="2" y="3" rx="2"/><path d="M12 17v4"/><path d="M8 21h8"/></svg>"##;

fn download_icon(size: f32, color: egui::Color32) -> egui::Image<'static> {
    egui::Image::from_bytes("bytes://horix-download.svg", DOWNLOAD_ICON).fit_to_exact_size(egui::vec2(size, size)).tint(color)
}

/// HORIX (web only): "Windows and Mac versions" in the title bar, to the download page.
/// `mid` is the middle of the bar, which the button centres on. Whether it was clicked.
pub fn desktop_title_button(ui: &mut egui::Ui, mid: f32) -> bool {
    let t = crate::theme::Tokens::get(ui.ctx());
    let (icon, text_h, pad, gap) = (14.0, 13.0, 9.0, 6.0);
    let text_w = text_h * DL_SHORT_ASPECT;
    // The bar lays its end out from the top: room down to the same distance below the middle.
    let room = (2.0 * (mid - ui.cursor().top())).clamp(24.0, 48.0);
    let (rect, r) = ui.allocate_exact_size(egui::vec2(pad + icon + gap + text_w + pad, room), egui::Sense::click());
    let rect = egui::Rect::from_center_size(rect.center(), egui::vec2(rect.width(), 24.0));
    let r = r.on_hover_cursor(egui::CursorIcon::PointingHand).on_hover_text(DOWNLOAD);
    let color = if r.hovered() { t.accent } else { t.text_dim };
    if r.hovered() {
        ui.painter().rect_filled(rect, t.radius_sm, t.hover);
    }
    ui.painter().rect_stroke(rect, t.radius_sm, egui::Stroke::new(1.0, t.field_border), egui::StrokeKind::Inside);
    let y = rect.center().y;
    download_icon(icon, color).paint_at(ui, egui::Rect::from_min_size(egui::pos2(rect.left() + pad, y - icon / 2.0), egui::vec2(icon, icon)));
    arabic("bytes://dl-short.svg", include_bytes!("dl_short.svg"), DL_SHORT_ASPECT, text_h, color)
        .paint_at(ui, egui::Rect::from_min_size(egui::pos2(rect.left() + pad + icon + gap, y - text_h / 2.0), egui::vec2(text_w, text_h)));
    r.clicked()
}

"""

def links(root: Path) -> None:
    edit(root, "crates/ui-egui/src/links.rs", [
        ('pub const DISCORD: &str = "https://discord.gg/artcraft";', f'pub const DISCORD: &str = "{FACEBOOK}";\npub const CONTACT: &str = "{WHATSAPP}";\npub const DOWNLOAD: &str = "{DOWNLOADS_PAGE}";'),
        ('pub const ARTCRAFT_WEBSITE: &str = "https://getartcraft.com";', f'pub const ARTCRAFT_WEBSITE: &str = "{SABER_SITE}";'),
        ('pub const APP_PAGE: &str = "https://getartcraft.com/apps/photocraft";', f'pub const APP_PAGE: &str = "{APP_SITE}";'),
        ('pub const TUTORIALS: &str = "https://getartcraft.com/tutorials";', f'pub const TUTORIALS: &str = "{SABER_SITE}";'),
        ('pub const GITHUB: &str = "https://github.com/storytold/photocraft";', f'pub const GITHUB: &str = "{SABER_SITE}";'),
        ('pub const ISSUES: &str = "https://github.com/storytold/photocraft/issues";', f'pub const ISSUES: &str = "{SABER_SITE}";'),
        (
            '&[("help.discord", DISCORD), ("help.website", APP_PAGE), ("help.artcraftWebsite", ARTCRAFT_WEBSITE), ("help.github", GITHUB), ("help.reportIssue", ISSUES)];',
            '&[("help.discord", DISCORD), ("help.contact", CONTACT), ("help.download", DOWNLOAD), ("help.website", APP_PAGE)];',
        ),
        ("//! bar all open these. URLs follow the crafting-app pattern (`getartcraft.com/apps/<app>`,\n//! `github.com/storytold/<app>`).",
         "//! bar all open these."),
    ])
    # PhotoCraft 0.24 draws About with the shared framework's dialog, from this data. Its links row
    # is HORIX's site and Saber Group's; the community button is the Facebook page.
    edit(root, "crates/ui-egui/src/dialogs/credits.rs", [
        ("""        AboutLink::new(tl!("PhotoCraft website"), crate::links::APP_PAGE),
        AboutLink::new(tl!("GitHub"), crate::links::GITHUB),
        AboutLink::new(tl!("ArtCraft"), crate::links::ARTCRAFT_WEBSITE),
""", f"""        AboutLink::new(tl!("{APP_NAME}"), crate::links::APP_PAGE),
        AboutLink::new(tl!("sabergroupacademy.com"), crate::links::ARTCRAFT_WEBSITE),
"""),
        ('tl!("Join us on Discord")', 'tl!("Saber Group Academy")'),
        ('tl!("PhotoCraft — an open-source, native image editor written in Rust.")',
         'tl!("PhotoCraft — the visionary AI editor by Saber Group.")'),
        ('.built_with("egui · wgpu · photocraft-engine")',
         '.mark(AboutImage::svg("HORIX", include_bytes!("../horix_symbol.svg").as_slice()))\n'
         '        .built_with(tl!("Built on open-source software. Required licence texts are included in the app."))'),
        ("use craft::ui::patterns::form_dialogs::{AboutInfo, AboutLink,",
         "use craft::ui::patterns::form_dialogs::{AboutImage, AboutInfo, AboutLicense, AboutLink,"),
        # The licence texts the app must carry, in the dialog's own Licenses tab (desktop() writes the file).
        ("HostedAbout::new(about_info(app), credits()).tab(tab);",
         'HostedAbout::new(about_info(app), credits()).licenses([AboutLicense::new("HORIX", include_str!("../horix_licenses.txt"))]).tab(tab);'),
    ])


def menus(root: Path) -> None:
    # PhotoCraft 0.24 keeps the menu command table in engine-core (shell_commands.rs). The Window >
    # Appearance menu lists the themes from theme.rs, see theme().
    edit(root, "crates/engine-core/src/shell_commands.rs", [
        ('("help.discord", "Join the ArtCraft Discord…", &["Help"], None),', '("help.discord", "Saber Group Academy on Facebook", &["Help"], None),\n    ("help.contact", "Contact Us: Courses & Services…", &["Help"], None),\n    ("help.download", "Download the Desktop App (Windows / Mac)…", &["Help"], None),'),
        ('("help.website", "PhotoCraft Website", &["Help"], None),', f'("help.website", "{APP_NAME} Website", &["Help"], None),'),
        ('    ("help.artcraftWebsite", "ArtCraft Website", &["Help"], None),\n', ""),
        ('    ("help.github", "PhotoCraft on GitHub", &["Help"], None),\n', ""),
        ('    ("help.reportIssue", "Report an Issue…", &["Help"], None),\n', ""),
    ])


def title_bar(root: Path) -> None:
    # In the browser HORIX puts a "desktop apps" button at the far end of the title bar (upstream
    # leaves that slot empty), shown while the bar has room for it.
    edit(root, "crates/ui-egui/src/panels/title_bar.rs", [
        ("    let title = title_text(app);\n    let out = TitleBar::new().show_titled(\n",
         "    let title = title_text(app);\n"
         "    let mut download = false;\n"
         "    let out = TitleBar::new().show_titled(\n"),
        ("        |_, _| {},\n    );\n",
         "        // HORIX (web): the Windows / macOS apps, one click away while the bar has room.\n"
         "        |ui, cx| {\n"
         "            if cfg!(target_arch = \"wasm32\") && ui.available_width() >= DESKTOP_ROOM {\n"
         "                download = crate::links::desktop_title_button(ui, cx.rect.center().y);\n"
         "            }\n"
         "        },\n"
         "    );\n"
         "    if download {\n"
         "        crate::links::open(app, ui.ctx(), crate::links::DOWNLOAD);\n"
         "    }\n"),
        ("// ----------------------------------------------------------------------------- title bar\n",
         "// ----------------------------------------------------------------------------- title bar\n\n"
         "/// HORIX: free room the title bar needs after its other controls for the desktop-apps button.\n"
         "const DESKTOP_ROOM: f32 = 120.0;\n"),
    ])


def logo(root: Path) -> None:
    assets = HERE / "assets"
    shutil.copyfile(assets / "horix-symbol.svg", root / "crates/ui-egui/src/horix_symbol.svg")
    # The title bar button's Arabic label, pre-shaped (tools/arabic_svg.py): width / height.
    svg = (assets / "text" / "dl-short.svg").read_text(encoding="utf-8")
    _, _, w, h = (float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split())
    shutil.copyfile(assets / "text" / "dl-short.svg", root / "crates/ui-egui/src/dl_short.svg")
    edit(root, "crates/ui-egui/src/links.rs", [
        ("pub fn url_for(", f"const DL_SHORT_ASPECT: f32 = {w / h:.4f};\n\n" + DESKTOP_BUTTONS + """/// HORIX: one line of Arabic, pre-shaped into white outlines, tinted.
fn arabic(uri: &'static str, bytes: &'static [u8], aspect: f32, height: f32, color: egui::Color32) -> egui::Image<'static> {
    egui::Image::from_bytes(uri, bytes).fit_to_exact_size(egui::vec2(height * aspect, height)).tint(color)
}

/// The HORIX falcon symbol, `height` tall, rendered by the egui_extras SVG loader.
pub fn logo(height: f32) -> egui::Image<'static> {
    egui::Image::from_bytes("bytes://horix-symbol.svg", include_bytes!("horix_symbol.svg").as_slice())
        .fit_to_exact_size(egui::vec2(height * 1051.0 / 753.0, height))
}

pub fn url_for("""),
    ])
    # Upstream's own Home (canvas/start_screen.rs) is never drawn: HORIX shows its own (patches/
    # 80-horix-home.diff). Its code only has to compile and carry no ArtCraft / Discord links.
    edit(root, "crates/ui-egui/src/canvas/start_screen.rs", [
        ("fn footer_links() -> [StartLink; 3] {", "fn footer_links() -> [StartLink; 2] {"),
        ("""        StartLink::url(tl!("Discord"), Some(IconId::new("note")), crate::links::DISCORD),
        StartLink::url(tl!("GitHub"), Some(IconId::new("link_layers")), crate::links::GITHUB),
""", """        StartLink::url(tl!("Saber Group Academy"), Some(IconId::new("note")), crate::links::DISCORD),
"""),
    ])


def theme(root: Path) -> None:
    """HORIX's dark theme: PhotoCraft's complete Pro layout in HORIX's own colours, the default.

    Since PhotoCraft 0.24 a theme is an id of the shared Craft framework, and it is drawn twice: the
    app's own parts from `Tokens::for_palette` (theme.rs), the framework's widgets (title bar,
    dialogs, menus, Preferences) from the framework's resolved tokens of the same id. So HORIX is a
    theme of its own, `horix.dark`: a palette here, and the same colours as a framework theme file
    (theme/horix-dark.json) the palette carries. Upstream's own themes stay as they are, except
    Studio (Dark), whose colours HORIX took: it is not offered and old files that name it (or `pro`,
    HORIX's name until 0.9) get HORIX."""
    ui = root / "crates/ui-egui/src"
    shutil.copyfile(HERE / "theme/horix-dark.json", ui / "theme/horix_dark.json")
    shutil.copyfile(HERE / "theme/horix_appearance.rs", ui / "prefs/prefs_ui/horix_appearance.rs")
    rel = "crates/ui-egui/src/theme.rs"
    edit(root, rel, [
        ("enum Palette {\n", "enum Palette {\n    /// HORIX: the Pro layout in HORIX's own colours (default).\n    Horix,\n"),
        ("panels, #282828 canvas (default).", "panels, #282828 canvas."),
        ("    const ALL: [Palette; 14] = [\n", "    const ALL: [Palette; 15] = [\n        Palette::Horix,\n"),
        ("pub fn all() -> [AppTheme; 14] {", "pub fn all() -> [AppTheme; 15] {"),
        ('            Palette::ProMedium => ("craft.artcraft", true),', '            Palette::Horix => (HORIX_ID, true),\n            Palette::ProMedium => ("craft.artcraft", true),'),
        ('            Palette::Pro => "Pro (Dark)",', '            Palette::Horix => "HORIX (Dark)",\n            Palette::Pro => "Pro (Dark)",'),
        # HORIX first in the Dark Theme row; Studio no longer offered.
        ("[Palette::ProMedium, Palette::Pro, Palette::Studio, Palette::SolarizedDark,", "[Palette::Horix, Palette::ProMedium, Palette::Pro, Palette::SolarizedDark,"),
        ("/// Photoshop's four interface brightnesses, darkest first.\n    const BRIGHTNESSES: [Palette; 4] = [Palette::Pro,",
         "/// Photoshop's four interface brightnesses, darkest (HORIX) first.\n    const BRIGHTNESSES: [Palette; 4] = [Palette::Horix,"),
        ("    /// The suite default, Pro (Medium Gray).\n    fn default() -> Self {\n        Self::from(Palette::ProMedium)",
         "    /// HORIX.\n    fn default() -> Self {\n        Self::from(Palette::Horix)"),
        ("tokens: Tokens::for_palette(palette), library: None }",
         "tokens: Tokens::for_palette(palette), library: (palette == Palette::Horix).then(|| Arc::clone(horix_def())) }"),
        ("palette_themes! {\n", "palette_themes! {\n    horix => Horix,\n"),
        ("unwrap_or_else(|| AppTheme::studio().tokens())", "unwrap_or_else(|| Tokens::for_palette(Palette::Horix))"),
        ("/// PhotoCraft's own palettes:", """/// HORIX's theme id: the Craft framework's own ids start with `craft.`.
pub const HORIX_ID: &str = "horix.dark";

/// HORIX's theme file, the framework's form of `Palette::Horix`.
pub const HORIX_THEME: &[u8] = include_bytes!("theme/horix_dark.json");

/// [`HORIX_THEME`] read once: the framework's widgets resolve their tokens from it.
pub fn horix_def() -> &'static Arc<ThemeDef> {
    static DEF: std::sync::LazyLock<Arc<ThemeDef>> = std::sync::LazyLock::new(|| {
        Arc::new(craft::theme::format::parse(HORIX_THEME).map(|parsed| parsed.theme).unwrap_or_else(|errors| panic!("horix_dark.json: {errors:?}")))
    });
    &DEF
}

/// PhotoCraft's own palettes:"""),
        ("    fn for_palette(kind: Palette) -> Self {\n        match kind {\n", """    fn for_palette(kind: Palette) -> Self {
        match kind {
            // The HORIX UI kit's colours; `pro` keeps the complete panel layout.
            Palette::Horix => Tokens {
                dark: kind.is_dark(),
                chrome: Color32::from_rgb(20, 20, 21),
                canvas: Color32::from_rgb(14, 14, 15),
                dock: Color32::from_rgb(17, 17, 18),
                card: Color32::from_rgb(26, 26, 28),
                card_border: Color32::from_rgb(40, 40, 44),
                field: Color32::from_rgb(35, 35, 38),
                field_border: Color32::from_rgb(52, 52, 57),
                hover: Color32::from_rgb(44, 44, 48),
                pressed: Color32::from_rgb(56, 56, 62),
                text: Color32::from_rgb(243, 239, 232),
                text_dim: Color32::from_rgb(150, 150, 158),
                text_faint: Color32::from_rgb(96, 96, 104),
                icon: Color32::from_rgb(196, 196, 204),
                accent: Color32::from_rgb(234, 153, 63),
                accent_soft: Color32::from_rgba_unmultiplied(234, 153, 63, 46),
                accent_border: Color32::from_rgba_unmultiplied(234, 153, 63, 120),
                accent_text: Color32::from_rgb(246, 200, 148),
                separator: Color32::from_rgb(38, 38, 42),
                shadow: Color32::from_black_alpha(140),
                primary_bg: Color32::from_rgb(243, 239, 232),
                primary_text: Color32::from_rgb(20, 19, 20),
                danger: Color32::from_rgb(240, 96, 96),
                warning: Color32::from_rgb(240, 190, 90),
                // Sharp corners (the HORIX UI kit's), the same in every HORIX app.
                radius_sm: 3.0,
                radius: 4.0,
                radius_lg: 6.0,
                bevel: false,
                pro: true,
                tab_strip: Color32::from_rgb(20, 20, 21),
                row_selected: Color32::from_rgb(44, 44, 48),
                histogram_bg: Color32::from_rgb(14, 14, 15),
                histogram_level: 225,
                caption_close: Color32::from_rgb(214, 60, 50),
                caption_close_text: Color32::WHITE,
                scrim: Color32::from_black_alpha(110),
            },
"""),
    ])
    edit(root, "crates/ui-egui/src/app/framework.rs", [
        ('/// PhotoCraft\'s theme in the dark mode when nobody chose one: Pro (Medium Gray).\nconst DEFAULT_DARK: &str = "craft.artcraft";',
         '/// The theme in the dark mode when nobody chose one: HORIX.\nconst DEFAULT_DARK: &str = crate::theme::HORIX_ID;'),
        ("Pro (Medium Gray) in the dark\n/// mode,", "HORIX in the dark\n/// mode,"),
        ("            suite: SuiteClient::memory(),", "            suite: horix_suite(),"),
        # HORIX's palette carries a definition, so the fallback can't be told by having none.
        ("            && shown.library().is_none()\n", "            && (shown.library().is_none() || default == crate::theme::HORIX_ID)\n"),
        ("fn build_host(", """/// The theme selection: in memory, with HORIX's theme in its library. (HORIX's preferences hold the
/// choice; see `open_suite`.)
fn horix_suite() -> SuiteClient {
    let mut suite = SuiteClient::memory();
    suite.watch().request(craft::theme_store::Op::Import { bytes: Arc::from(crate::theme::HORIX_THEME), as_copy: false });
    suite.sync();
    suite
}

fn build_host("""),
        # The shared folder (.../ArtCraft/themes) belongs to the ArtCraft apps: there their theme
        # choice would replace HORIX's, and HORIX would create the folder on every computer.
        ("""        // A nightly keeps its in-memory suite; never open the stable shared theme store.
        if !crate::os_window::stable_services_allowed() {
            return;
        }
""", """        // HORIX keeps its in-memory suite: the shared folder is the ArtCraft apps' own, and a theme
        // chosen in one of them would replace HORIX's here.
        if !OPEN_SHARED_SUITE {
            return;
        }
"""),
        ("impl Default for Framework {", "/// HORIX does not follow the ArtCraft apps' shared theme choice (`Framework::open_suite`).\nconst OPEN_SHARED_SUITE: bool = false;\n\nimpl Default for Framework {"),
    ])
    edit(root, "crates/engine-core/src/prefs.rs", [
        ('            dark_theme: "craft.artcraft".into(),', '            dark_theme: "horix.dark".into(),'),
    ])
    edit(root, "crates/engine-core/src/prefs/theme_ids.rs", [
        ('        "pro" | "prodark" | "photoshop" | "dark" => ("craft.pro", true),',
         '        // HORIX was named `pro` until 0.9; Studio (Dark) is HORIX\'s look and no longer offered.\n'
         '        "horix" | "horixpro" | "horixdark" | "pro" | "prodark" | "photoshop" | "dark" | "studio" | "studiodark" => ("horix.dark", true),'),
        ('        "studio" | "studiodark" => ("craft.studio", true),\n', ""),
    ])
    # The Appearance rows of Preferences > Interface: HORIX's own (theme/horix_appearance.rs). The
    # framework's page lists its built-in themes by their suite names (one is "ArtCraft") without
    # HORIX, and has Contrast and Motion rows whose choice PhotoCraft never saves.
    edit(root, "crates/ui-egui/src/prefs/prefs_ui/custom_rows.rs", [
        ("let out = AppearancePage::new(&self.suite, Bind::bound(&mut change)).favorites(&favorites).text_size(false).system_dark(system_dark).show(ui);",
         "let toggled = super::horix_appearance::rows(ui, &mut change, &favorites, system_dark);"),
        ("if let Some(id) = out.favorite_toggled {", "if let Some(id) = toggled {"),
        ("use craft::theme_store::ui::AppearancePage;\n", ""),
        ("use craft::theme_store::{SelectionChange, SuiteView};", "use craft::theme_store::SelectionChange;"),
        ("pub(super) struct PrefsCustom {\n    suite: SuiteView,\n", "pub(super) struct PrefsCustom {\n"),
        ("            suite: app.framework.suite().view(),\n", ""),
    ])
    edit(root, "crates/ui-egui/src/app/framework.rs", [
        ("    /// The suite: the Preferences window's theme rows read it, and tests put themes in its library.\n",
         "    /// The suite: tests put themes in its library.\n    #[cfg_attr(not(test), allow(dead_code))] // HORIX: Preferences reads theme.rs instead\n"),
    ])
    edit(root, "crates/ui-egui/src/prefs/prefs_ui.rs", [
        ("mod appearance;\n", "mod appearance;\nmod horix_appearance;\n"),
    ])
    edit(root, "apps/photocraft-web/src/web.rs", [("AppTheme::pro()", "AppTheme::horix()")])


SUBJECT_PRIOR = '''    for v in &mut out {
        *v = (*v - lo) / r;
    }
    focus_prior(&mut out, w, h);
    out
}

/// SG - PS: spatial prior around the salient mass. The centroid and spread of the most salient
/// pixels locate the subject; saliency far from it (a busy background that happens to contrast)
/// is damped with a Gaussian, so the GrabCut seeds stay on one object. Measured with
/// apps/sg-ps/segeval: mean IoU 0.756 -> 0.867 over 15 cases; busy backgrounds 0.26 -> 0.94.
fn focus_prior(sal: &mut [f32], w: usize, h: usize) {
    let (mut sx, mut sy, mut sw) = (0f64, 0f64, 0f64);
    for y in 0..h {
        for x in 0..w {
            let v = (sal[y * w + x] as f64).powi(4);
            sx += v * x as f64;
            sy += v * y as f64;
            sw += v;
        }
    }
    if sw <= 1e-9 {
        return;
    }
    let (cx, cy) = (sx / sw, sy / sw);
    let (mut vx, mut vy) = (0f64, 0f64);
    for y in 0..h {
        for x in 0..w {
            let v = (sal[y * w + x] as f64).powi(4);
            vx += v * (x as f64 - cx).powi(2);
            vy += v * (y as f64 - cy).powi(2);
        }
    }
    let sdx = (vx / sw).sqrt().max(w as f64 * 0.12) * PRIOR_SPREAD;
    let sdy = (vy / sw).sqrt().max(h as f64 * 0.12) * PRIOR_SPREAD;
    for y in 0..h {
        for x in 0..w {
            let (dx, dy) = ((x as f64 - cx) / sdx, (y as f64 - cy) / sdy);
            sal[y * w + x] *= (-(dx * dx + dy * dy) / 2.0).exp() as f32;
        }
    }
    let hi = sal.iter().copied().fold(0.0f32, f32::max).max(1e-6);
    for v in sal.iter_mut() {
        *v /= hi;
    }
}'''


def better_select_subject(root: Path) -> None:
    edit(root, "crates/algo/src/segment/subject.rs", [
        ("""    for v in &mut out {
        *v = (*v - lo) / r;
    }
    out
}""", SUBJECT_PRIOR),
        ("const SIGMA_SPA: f32 = 0.25;",
         "const SIGMA_SPA: f32 = 0.25;\n/// Width of the subject prior, in standard deviations of the salient mass (tuned with segeval).\n"
         "const PRIOR_SPREAD: f64 = 1.5;"),
    ])


KEYBOARD_SCRIPT = """  <script>
    // SG - PS: while the editor is open, keyboard shortcuts belong to the editor, not the browser.
    // The listener runs in the capture phase and only cancels the browser's default action, so the
    // editor still receives every key. Ctrl/Cmd+C/V/X keep their default: the browser must fire the
    // copy, paste and cut events the editor reads the clipboard from. F12 stays the developer tools.
    (function () {
      var clipboard = { c: 1, v: 1, x: 1 };
      function lockKeys() {
        if (navigator.keyboard && navigator.keyboard.lock) navigator.keyboard.lock().catch(function () {});
      }
      // Chrome never lets a page cancel Ctrl+N, Ctrl+T, Ctrl+W or Ctrl+Tab, except in fullscreen
      // with the Keyboard Lock API. F11 therefore enters the page's own fullscreen and locks the keys
      // (hold Esc to leave).
      function toggleFullscreen() {
        if (document.fullscreenElement) document.exitFullscreen().catch(function () {});
        else document.documentElement.requestFullscreen().then(lockKeys).catch(function () {});
      }
      document.addEventListener('fullscreenchange', function () {
        if (!document.fullscreenElement && navigator.keyboard && navigator.keyboard.unlock) navigator.keyboard.unlock();
      });
      window.addEventListener('keydown', function (e) {
        if (e.target && /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) return;
        var k = (e.key || '').toLowerCase();
        if (k === 'f12') return;
        if (k === 'f11') { e.preventDefault(); toggleFullscreen(); return; }
        var cmd = e.ctrlKey || e.metaKey;
        // The physical key too: with an Arabic (or other non-Latin) layout Ctrl+C reports e.key 'ؤ'.
        var code = (e.code || '').replace(/^Key/, '').toLowerCase();
        if (cmd && !e.altKey && (clipboard[k] || clipboard[code])) return;
        if (cmd || e.altKey || k === 'alt' || /^f([1-9]|10)$/.test(k)) e.preventDefault();
      }, true);
      // Releasing Alt (or F10) would move the keyboard to the browser's menu (Windows) and the
      // editor would stop getting keys: Alt+click in the Layers panel, Alt+drag, Ctrl+Alt+G...
      window.addEventListener('keyup', function (e) {
        if (e.target && /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) return;
        var k = (e.key || '').toLowerCase();
        if (k === 'alt' || k === 'f10') e.preventDefault();
      }, true);
      // Ctrl+wheel and pinch zoom the canvas, not the page.
      window.addEventListener('wheel', function (e) { if (e.ctrlKey) e.preventDefault(); }, { passive: false, capture: true });
      // (Closing the tab with unsaved work asks first: the app does that itself.)
      // One-time hint about F11.
      var HINT = 'sgps.hint.fullscreen';
      function showHint() {
        try { if (localStorage.getItem(HINT)) return; } catch (err) {}
        var d = document.createElement('div');
        d.id = 'sgps_hint';
        d.dir = 'rtl';
        d.innerHTML = '<span>اضغط <b><bdi>F11</bdi></b> لوضع ملء الشاشة: كل الاختصارات، حتى <bdi>Ctrl+N</bdi> و <bdi>Ctrl+W</bdi>، هتشتغل للبرنامج بس. للخروج اضغط مطوّلًا على <bdi>Esc</bdi>.<br>ولو المتصفح سألك عن الخطوط اختار <b><bdi>Allow</bdi></b>: خطوط جهازك هتظهر في أداة النص.</span>' +
          '<button type="button" aria-label="إغلاق">×</button>';
        d.querySelector('button').onclick = function () {
          d.remove();
          try { localStorage.setItem(HINT, '1'); } catch (err) {}
        };
        document.body.appendChild(d);
        setTimeout(function () { if (d.isConnected) d.remove(); }, 12000);
      }
      var waitForApp = setInterval(function () {
        if (!document.getElementById('sgps_loading')) { clearInterval(waitForApp); setTimeout(showHint, 1500); }
      }, 500);
    })();
  </script>
  <style>
    #sgps_hint { position: fixed; left: 50%; bottom: 36px; transform: translateX(-50%); z-index: 10;
      max-width: calc(100% - 32px); display: flex; gap: 12px; align-items: center; padding: 10px 14px;
      background: #2A2727; color: #F3EFE8; border: 1px solid #443D3A; border-radius: 8px;
      font: 13px/1.5 Inter, system-ui, 'Segoe UI', Tahoma, sans-serif; box-shadow: 0 6px 24px rgba(0,0,0,.45); }
    #sgps_hint b { color: #EA993F; }
    #sgps_hint button { background: none; border: 0; color: #EA993F; font-size: 18px; cursor: pointer; padding: 0 4px; }
  </style>
"""


FONTS_SCRIPT = """  <script>
    // SG - PS: fonts installed on this computer, through the Local Font Access API (Chrome / Edge).
    // Type > Load Device Fonts calls sgpsLoadDeviceFonts(); after the first time, the fonts load
    // again by themselves on the first click (the browser remembers the permission).
    (function () {
      var ENABLED = 'sgps.deviceFonts';
      var toastEl = null, toastTimer = null;
      function toast(html, ms) {
        if (!toastEl) {
          toastEl = document.createElement('div');
          toastEl.id = 'sgps_toast';
          toastEl.dir = 'rtl';
          document.body.appendChild(toastEl);
        }
        toastEl.innerHTML = html;
        toastEl.style.display = 'block';
        clearTimeout(toastTimer);
        if (ms) toastTimer = setTimeout(function () { toastEl.style.display = 'none'; }, ms);
      }
      var running = false, seen = {};
      async function load(quiet) {
        if (running) return;
        if (!window.queryLocalFonts) {
          if (!quiet) toast('المتصفح ده مش بيسمح بقراءة خطوط الجهاز. افتح البرنامج من <b>Chrome</b> أو <b>Edge</b>.', 8000);
          return;
        }
        var register = window.wasmBindings && window.wasmBindings.sgps_register_font;
        if (!register) return;
        var fonts;
        try { fonts = await window.queryLocalFonts(); } catch (e) {
          if (!quiet) toast('محتاج إذنك: لما المتصفح يسأل، اختار <b>Allow</b> عشان البرنامج يقرا خطوط جهازك.', 9000);
          return;
        }
        running = true;
        var families = {}, files = 0, skipped = 0;
        toast('جاري تحميل خطوط جهازك…');
        for (var i = 0; i < fonts.length; i++) {
          try {
            var blob = await fonts[i].blob();
            // Faces of one collection file share the blob: register each file once.
            var key = blob.size + '|' + fonts[i].family;
            if (seen[key]) continue;
            seen[key] = 1;
            if (blob.size > 40 * 1024 * 1024) { skipped++; continue; }
            var names = register(new Uint8Array(await blob.arrayBuffer()));
            if (names) names.split('\\n').forEach(function (n) { families[n] = 1; });
            files++;
          } catch (e) { skipped++; }
          if (i % 20 === 0) {
            toast('جاري تحميل خطوط جهازك… ' + Math.round(100 * i / fonts.length) + '%');
            await new Promise(function (r) { setTimeout(r, 0); });
          }
        }
        running = false;
        try { localStorage.setItem(ENABLED, '1'); } catch (e) {}
        var n = Object.keys(families).length;
        if (quiet && !n) { if (toastEl) toastEl.style.display = 'none'; return; }
        toast(n ? 'تم تحميل <b>' + n + '</b> خط من جهازك. هتلاقيهم في قائمة الخطوط في أداة النص (<bdi>T</bdi>).'
                : 'مفيش خطوط جديدة اتحمّلت من الجهاز.', 7000);
      }
      window.sgpsLoadDeviceFonts = function () { load(false); };
      // Device fonts load by themselves: on the first click of every visit the page asks the
      // browser (Chrome shows its "use your fonts" prompt once; after Allow it never asks again).
      // A page cannot read installed fonts before that click: browsers require a user gesture.
      if (window.queryLocalFonts) {
        window.addEventListener('pointerdown', function first() {
          window.removeEventListener('pointerdown', first, true);
          var go = function () { setTimeout(function () { load(true); }, 0); };
          if (!navigator.permissions) return go();
          navigator.permissions.query({ name: 'local-fonts' }).then(function (p) {
            if (p.state !== 'denied') go();
          }).catch(go);
        }, true);
      }
    })();
  </script>
  <style>
    #sgps_toast { display: none; position: fixed; right: 16px; bottom: 36px; z-index: 11; max-width: min(460px, calc(100% - 32px));
      padding: 10px 14px; background: #2A2727; color: #F3EFE8; border: 1px solid #443D3A; border-radius: 8px;
      font: 13px/1.5 Inter, system-ui, 'Segoe UI', Tahoma, sans-serif; box-shadow: 0 6px 24px rgba(0,0,0,.45); }
    #sgps_toast b { color: #EA993F; }
  </style>
"""


WAITLIST_SCRIPT = """  <div id="sgps_wl" dir="rtl" hidden>
    <form id="sgps_wl_form" novalidate>
      <button type="button" class="x" aria-label="إغلاق" data-close>×</button>
      <div class="badge" id="sgps_wl_badge">قريبًا</div>
      <h2 id="sgps_wl_title">احجز تجربتك المجانية</h2>
      <p id="sgps_wl_lead">سيب بياناتك وفريق صابر جروب هيتواصل معاك على واتساب.</p>
      <label>الاسم<input name="name" autocomplete="name" required maxlength="80"></label>
      <label>رقم الواتساب<input name="phone" type="tel" inputmode="tel" autocomplete="tel" required placeholder="01xxxxxxxxx" dir="ltr"></label>
      <fieldset>
        <legend>مهتم تتعلم إيه؟ (اختار كل اللي يهمك)</legend>
        <label class="chk"><input type="checkbox" name="interests" value="graphic-design-101">تصميم جرافيك من الصفر <small>Graphic Design 101</small></label>
        <label class="chk"><input type="checkbox" name="interests" value="advertising-mastery">تصميم إعلانات احترافي <small>Advertising Mastery</small></label>
        <label class="chk"><input type="checkbox" name="interests" value="ai-101">الذكاء الاصطناعي من الصفر <small>AI &amp; Automation 101</small></label>
        <label class="chk"><input type="checkbox" name="interests" value="ai-mastery">بناء Agents وأتمتة الشغل <small>AI &amp; Automation Mastery</small></label>
        <label class="chk"><input type="checkbox" name="interests" value="ai-100x-creatives">AI للصور والفيديو والحملات <small>AI 100x Creatives</small></label>
        <label class="chk"><input type="checkbox" name="interests" value="not-sure">لسه مش متأكد، محتاج حد يساعدني أختار</label>
      </fieldset>
      <label class="chk consent"><input type="checkbox" name="consent">موافق إن فريق صابر جروب يتواصل معايا على واتساب</label>
      <p class="err" id="sgps_wl_err" role="alert"></p>
      <button type="submit" class="go">ابعت</button>
    </form>
    <div id="sgps_wl_done" hidden>
      <button type="button" class="x" aria-label="إغلاق" data-close>×</button>
      <h2>تمام، وصلتنا بياناتك ✓</h2>
      <p id="sgps_wl_done_text"></p>
      <a class="go" id="sgps_wl_wa" target="_blank" rel="noopener">كلّمنا على واتساب دلوقتي</a>
    </div>
  </div>
  <script>
    // HORIX waitlist form: /?waitlist=early opens it (the old ?waitlist=SG-AI links as well).
    (function () {
      var WHATSAPP = '__WHATSAPP__';
      var NAMES = { 'early': 'بدائل After Effects و Premiere' };
      var box = document.getElementById('sgps_wl'), form = document.getElementById('sgps_wl_form');
      var done = document.getElementById('sgps_wl_done'), err = document.getElementById('sgps_wl_err');
      var product = 'general';
      function field(n) { return form.querySelector('[name=' + n + ']'); }
      function open(p) {
        product = NAMES[p] ? p : 'general';
        var soon = product !== 'general';
        document.getElementById('sgps_wl_badge').hidden = !soon;
        document.getElementById('sgps_wl_title').textContent = soon ? 'احجز تجربتك المُبكرة' : 'احجز تجربتك المجانية';
        document.getElementById('sgps_wl_lead').textContent = soon
          ? NAMES[product] + ' جاية قريب. سيب بياناتك وهنبلغك أول ما تنزل، وتكون من أول اللي يجربوها.'
          : 'سيب بياناتك وفريق صابر جروب هيتواصل معاك على واتساب يحدد معاك تجربتك المجانية.';
        err.textContent = '';
        form.hidden = false; done.hidden = true; box.hidden = false;
        setTimeout(function () { field('name').focus(); }, 50);
      }
      function close() { box.hidden = true; }
      window.sgpsOpenWaitlist = open;
      box.addEventListener('click', function (e) { if (e.target === box || e.target.hasAttribute('data-close')) close(); });
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !box.hidden) close(); });
      form.addEventListener('submit', function (e) {
        e.preventDefault();
        var name = field('name').value.trim(), phone = field('phone').value.trim();
        var digits = phone.replace(/\\D/g, '');
        if (!name) { err.textContent = 'اكتب اسمك.'; return; }
        if (digits.length < 8 || digits.length > 15) { err.textContent = 'اكتب رقم واتساب صحيح.'; return; }
        if (!field('consent').checked) { err.textContent = 'محتاجين موافقتك عشان نقدر نتواصل معاك.'; return; }
        var interests = Array.prototype.filter.call(form.querySelectorAll('[name=interests]'), function (c) { return c.checked; })
          .map(function (c) { return c.value; });
        var btn = form.querySelector('.go'); btn.disabled = true; err.textContent = '';
        fetch('waitlist.php', { method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ name: name, phone: phone, product: product, interests: interests, consent: true, page: location.pathname + location.search }) })
          .then(function (r) { return r.json().then(function (j) { return [r.status, j]; }); })
          .then(function (res) {
            if (res[1] && res[1].ok) {
              var soon = product !== 'general';
              document.getElementById('sgps_wl_done_text').textContent = soon
                ? 'هنبلغك على واتساب أول ما البدائل تنزل، وتكون من أول اللي يجربوها.'
                : 'فريقنا هيتواصل معاك قريب يحدد معاك تجربتك المجانية.';
              var msg = 'مرحبًا، أنا ' + name + ' وسجلت في HORIX' + (soon ? ' وعايز أحجز تجربتي المُبكرة لـ' + NAMES[product] : ' وعايز أحجز تجربتي المجانية');
              document.getElementById('sgps_wl_wa').href = WHATSAPP + '?text=' + encodeURIComponent(msg);
              form.hidden = true; done.hidden = false; form.reset();
            } else if (res[0] === 429) {
              err.textContent = 'طلبات كتير من نفس الجهاز، جرّب كمان شوية أو كلّمنا على واتساب.';
            } else {
              err.textContent = 'حصلت مشكلة في الإرسال، جرّب تاني أو كلّمنا على واتساب.';
            }
          })
          .catch(function () { err.textContent = 'مفيش اتصال بالإنترنت، جرّب تاني.'; })
          .then(function () { btn.disabled = false; });
      });
      var q = new URLSearchParams(location.search).get('waitlist');
      if (q) {
        var wanted = /^(early|SG-*(AI|PR|AE))$/i.test(q.replace(/[\\s-]+/g, '-')) ? 'early' : 'general';
        var wait = setInterval(function () {
          if (!document.getElementById('sgps_loading')) { clearInterval(wait); open(NAMES[wanted] ? wanted : 'general'); }
        }, 400);
      }
    })();
  </script>
  <style>
    #sgps_wl { position: fixed; inset: 0; z-index: 20; display: flex; align-items: center; justify-content: center;
      padding: 16px; background: rgba(0,0,0,.6); font: 14px/1.6 Inter, system-ui, 'Segoe UI', Tahoma, sans-serif; color: #F3EFE8; }
    #sgps_wl[hidden], #sgps_wl [hidden] { display: none !important; }
    #sgps_wl form, #sgps_wl_done { position: relative; width: min(460px, 100%); max-height: calc(100vh - 32px); overflow: auto;
      background: #2A2727; border: 1px solid #443D3A; border-radius: 12px; padding: 20px 22px; box-shadow: 0 12px 40px rgba(0,0,0,.5); }
    #sgps_wl h2 { margin: 0 0 6px; font-size: 20px; color: #F3EFE8; }
    #sgps_wl p { margin: 0 0 14px; color: #C4BDB4; }
    #sgps_wl .badge { display: inline-block; margin-bottom: 8px; padding: 2px 10px; border-radius: 999px; background: #D63C32; color: #F3EFE8; font-size: 12px; }
    #sgps_wl label { display: block; margin-bottom: 10px; color: #ddd; }
    #sgps_wl input[name=name], #sgps_wl input[name=phone] { display: block; width: 100%; box-sizing: border-box; margin-top: 4px; padding: 9px 10px;
      background: #141314; color: #F3EFE8; border: 1px solid #443D3A; border-radius: 8px; font: inherit; }
    #sgps_wl input:focus { outline: 2px solid #EA993F; outline-offset: -1px; }
    #sgps_wl fieldset { border: 1px solid #443D3A; border-radius: 8px; margin: 4px 0 12px; padding: 8px 12px 2px; }
    #sgps_wl legend { padding: 0 6px; color: #EA993F; }
    #sgps_wl .chk { display: flex; gap: 8px; align-items: baseline; margin-bottom: 8px; }
    #sgps_wl .chk input { accent-color: #EA993F; }
    #sgps_wl .chk small { color: #8f8885; margin-inline-start: auto; direction: ltr; }
    #sgps_wl .consent { color: #F3EFE8; }
    #sgps_wl .err { color: #ff8a70; min-height: 1.2em; margin: 0 0 8px; }
    #sgps_wl .go { display: block; width: 100%; box-sizing: border-box; padding: 10px; border: 0; border-radius: 8px; background: #D63C32;
      color: #F3EFE8; font: inherit; font-weight: 700; text-align: center; text-decoration: none; cursor: pointer; }
    #sgps_wl .go:disabled { opacity: .6; cursor: wait; }
    #sgps_wl .x { position: absolute; top: 8px; left: 10px; background: none; border: 0; color: #EA993F; font-size: 22px; cursor: pointer; }
  </style>
"""


def device_fonts(root: Path) -> None:
    """Fonts installed on the computer, in the browser build (upstream only reads them on desktop).
    Registering a font moves upstream's shared font generation, so the font menus refresh."""
    # PhotoCraft 0.20 moved the Type tool to tools/type_tool.rs (still `photocraft_ui_egui::type_tool`).
    edit(root, "crates/ui-egui/src/tools/type_tool.rs", [(
        "pub use fonts::{families, style_label, styles, warm_fonts};\n",
        """pub use fonts::{families, style_label, styles, warm_fonts};

/// HORIX: set by Type > Load Device Fonts; the web shell picks it up and asks the browser.
pub static DEVICE_FONTS_REQUESTED: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);

/// HORIX: registers a font file (TTF/OTF/TTC) while the app runs. Returns its family names.
pub fn register_font(bytes: Vec<u8>) -> Vec<String> {
    photocraft_text::shared().lock().map(|mut e| e.fonts.register_font_data(bytes)).unwrap_or_default()
}
""")])
    edit(root, "crates/engine-core/src/shell_commands.rs", [
        ('    ("edit.search", "Search…", &["Edit"], Some("Cmd+F")),',
         '    ("edit.search", "Search…", &["Edit"], Some("Cmd+F")),\n'
         '    ("type.loadDeviceFonts", "Load Device Fonts…", &["Type"], None),'),
    ])
    # PhotoCraft 0.20 split menus.rs: the enable rules are in menus/state.rs, the UI-side
    # commands in menus/invoke.rs (which returns Option<Result>).
    edit(root, "crates/ui-egui/src/menus/state.rs", [
        ('| "help.about" | "help.systemInfo" | "edit.search" => true,',
         '| "help.about" | "help.systemInfo" | "edit.search" | "type.loadDeviceFonts" => true,'),
    ])
    edit(root, "crates/ui-egui/src/menus/invoke.rs", [
        ("""    if let Some(url) = crate::links::url_for(id) {
        return Some(Ok(crate::links::open(app, ctx, url)));
    }""", """    if let Some(url) = crate::links::url_for(id) {
        return Some(Ok(crate::links::open(app, ctx, url)));
    }
    if id == "type.loadDeviceFonts" {
        crate::type_tool::DEVICE_FONTS_REQUESTED.store(true, std::sync::atomic::Ordering::Relaxed);
        app.ui.status = "Loading the fonts installed on this computer…".into();
        return Some(Ok(Value::Null));
    }"""),
    ])
    edit(root, "apps/photocraft-web/src/web.rs", [
        ("""        self.serve_fonts(ctx);
        self.app.logic_frame(ctx, frame);""", """        self.serve_fonts(ctx);
        if photocraft_ui_egui::type_tool::DEVICE_FONTS_REQUESTED.swap(false, std::sync::atomic::Ordering::Relaxed) {
            call_page("sgpsLoadDeviceFonts");
        }
        self.app.logic_frame(ctx, frame);"""),
        ("fn query() -> String {", """/// HORIX: calls `window[name]()` defined by the page (index.html), if it exists.
fn call_page(name: &str) {
    use wasm_bindgen::JsCast;
    let Some(window) = web_sys::window() else { return };
    if let Ok(f) = js_sys::Reflect::get(&window, &name.into())
        && let Some(f) = f.dyn_ref::<js_sys::Function>()
    {
        let _ = f.call0(&window);
    }
}

/// HORIX: registers a font file read by the page (Local Font Access API). Returns the family
/// names, one per line.
#[wasm_bindgen::prelude::wasm_bindgen]
pub fn sgps_register_font(bytes: Vec<u8>) -> String {
    photocraft_ui_egui::type_tool::register_font(bytes).join("\\n")
}

fn query() -> String {"""),
    ])
    edit(root, "apps/photocraft-web/index.html", [("</body>", FONTS_SCRIPT + "</body>")])
    whatsapp = WHATSAPP.split("?")[0]
    edit(root, "apps/photocraft-web/index.html", [("</body>", WAITLIST_SCRIPT.replace("__WHATSAPP__", whatsapp) + "</body>")])


def web_page_behaviour(root: Path) -> None:
    edit(root, "apps/photocraft-web/index.html", [("</body>", KEYBOARD_SCRIPT + "</body>")])
    # A new storage key: browsers that ran the original build start from the SG - PS defaults
    # (Maro theme, Essentials workspace) instead of the old saved theme.
    edit(root, "apps/photocraft-web/src/web.rs", [
        # A new key when the defaults change, so returning visitors get them (HORIX theme).
        ('const PREFS_KEY: &str = "photocraft.preferences";', 'const PREFS_KEY: &str = "horix.preferences";'),
    ])


def web(root: Path) -> None:
    edit(root, "apps/photocraft-web/Cargo.toml", [('name = "photocraft-web"\npath = "src/main.rs"', 'name = "sg-ps"\npath = "src/main.rs"')])
    shutil.copyfile(HERE / "assets" / "horix-favicon.svg", root / "apps/photocraft-web/horix-favicon.svg")
    # The loading screen: HORIX's, shared by the HORIX family (horix-common/horix_rebrand.py).
    sys.path.insert(0, str(HERE.parent / "horix-common"))
    import horix_rebrand as hx
    loading, loader_css, loader_script = hx.horix_loader(
        "HORIX", "THE VISIONARY AI EDITOR", box="photocraft_loading", stalled="photocraft_stalled",
        box_js="sgps_loading", stalled_js="sgps_stalled")
    edit(root, "apps/photocraft-web/index.html", [
        ('data-bin="photocraft-web"', 'data-bin="sg-ps"'),
        ("<title>PhotoCraft</title>", f'<title>{APP_NAME}</title>\n  <link data-trunk rel="icon" href="horix-favicon.svg">\n'
                                      f'  <meta name="theme-color" content="#0E0E0F">'),
        # The loading screen takes the default HORIX (Dark) theme's neutral canvas and dim text,
        # so the first frame of the app follows it without a colour jump (it read reddish).
        ("background: #262626;", "background: #0E0E0F;"),
        ("color: #b8b8b8;", "color: #96969E;"),
        ("color: #e0e0e0;", "color: #EA993F;"),
        ("<p>Loading PhotoCraft&hellip;</p>", loading),
        ("""    <p id="photocraft_stalled">This is taking longer than usual. If PhotoCraft doesn't start, its files may have failed to
      download or come from a different version of this page. <a href="">Reload</a> to try again; the browser
      console lists what failed.</p>""",
         """    <p id="photocraft_stalled">التحميل واقف من شوية. اتأكد من النت و<a href="">اعمل Reload</a>، ولو فضلت المشكلة كلّمنا.</p>"""),
        ("  </style>\n  <noscript>\n", loader_css + "  </style>\n  <noscript>\n"),
        ("<p>PhotoCraft needs JavaScript to run. Allow JavaScript for this site, then <a href=\"\">Reload</a> to start.</p>",
         "<p dir=\"rtl\">HORIX محتاج JavaScript عشان يشتغل. اسمح بيه للموقع ده وبعدين <a href=\"\">اعمل Reload</a>.</p>"),
        # The app reveals this message when it stops (0.24); until then HORIX had its own overlay.
        ("""    <p><strong>PhotoCraft stopped.</strong></p>
    <p>Changes since the last save in this tab can't be recovered. <a href="">Reload</a> to start again.</p>
""", f"""    <p dir="rtl"><strong>البرنامج وقف بسبب مشكلة</strong></p>
    <p dir="rtl">التعديلات من بعد آخر حفظ مش هترجع. <a href="">اعمل Reload</a> وكمّل. لو المشكلة اتكررت صوّر الرسالة دي و<a href="{WHATSAPP}" target="_blank" rel="noopener">ابعتهالنا على واتساب</a> عشان نصلّحها.</p>
"""),
        ("background: rgba(38, 38, 38, 0.92);", "background: rgba(14, 14, 15, 0.94);"),
        ("</body>", loader_script + "</body>"),
    ])
    edit(root, "apps/photocraft-web/src/web.rs", [(
        '"<p>PhotoCraft failed to start: {e:?}</p><p>A browser with WebGPU or WebGL2 is required.</p>"',
        '"<p>HORIX مقدرش يشتغل على المتصفح ده. جرّب آخر نسخة من Chrome أو Edge (محتاج WebGPU أو WebGL2).</p><p dir=\\"ltr\\">{e:?}</p>"',
    )])
    for rel in ("apps/photocraft-web/index.html", "apps/photocraft-web/src/web.rs", "apps/photocraft-web/src/main.rs",
                "apps/photocraft-web/src/diagnostics.rs"):
        path = root / rel
        text = path.read_text(encoding="utf-8")
        text = re.sub(r"photocraft([_-])(canvas|loading|stalled|stopped)", r"sgps\1\2", text)
        path.write_text(text, encoding="utf-8")



NAME_RE = re.compile(r"(?<![A-Za-z0-9_])Photo[cC]raft(?![A-Za-z0-9_])")


def rename_everywhere(root: Path) -> int:
    """PhotoCraft/Photocraft as a standalone word -> SG - PS, in sources, translations and the web page.
    Identifiers (PhotocraftApp, photocraft_engine, ...) are untouched: they never reach the UI."""
    count = 0
    for path in list(root.glob("crates/**/*.rs")) + list(root.glob("apps/**/*.rs")) + \
            list(root.glob("crates/ui-egui/src/i18n/*.tsv")) + [root / "apps/photocraft-web/index.html"]:
        text = path.read_text(encoding="utf-8")
        new, n = NAME_RE.subn(APP_NAME, text)
        if n:
            path.write_text(new, encoding="utf-8")
            count += n
    return count


def desktop(root: Path) -> None:
    """The native desktop app (Windows/macOS): HORIX icons, Saber names, own data folder."""
    # Every upstream app icon becomes HORIX's, by kind and size (assets/app-icon/, made from
    # assets/desktop/horix-1024.png): the title-bar mark (brand.rs), installers, the window icon.
    icons = HERE / "assets" / "app-icon"
    replaced = 0
    for f in sorted((root / "assets/app-icon").rglob("*")):
        size = re.search(r"(\d+)x\1|-(\d+)\.png$", f.as_posix())
        if f.suffix == ".png" and size:
            src = icons / f"icon-{size.group(1) or size.group(2)}.png"
        elif f.suffix in (".ico", ".icns"):
            src = icons / f"icon{f.suffix}"
        elif f.suffix == ".svg":
            src = icons / "icon.svg"
        else:
            continue
        if not src.is_file():
            sys.exit(f"rebrand: no HORIX icon for {f.relative_to(root)}")
        shutil.copyfile(src, f)
        replaced += 1
    if replaced < 5:
        sys.exit(f"rebrand: assets/app-icon: only {replaced} icons replaced")
    edit(root, "apps/photocraft/build.rs", [
        ('.set("CompanyName", "Learning Machines LLC")', '.set("CompanyName", "Saber Group Academy")'),
        ('.set("OriginalFilename", "photocraft.exe")', '.set("OriginalFilename", "HORIX.exe")'),
        ('.set("InternalName", "photocraft")', '.set("InternalName", "HORIX")'),
    ])
    # PhotoCraft 0.24 shares the folder rules with photocraft-cli (crates/automation).
    edit(root, "crates/automation/src/app_dirs.rs", [
        ('pub const PORTABLE_DATA_DIR: &str = "PhotoCraftData";', 'pub const PORTABLE_DATA_DIR: &str = "HORIX-Data";'),
        ("""    let platform = platform_dir(&env);
    let Some((exe_dir, marker)) = exe_dir.and_then(|d| portable_marker(d).map(|m| (d, m))) else {
        return DataDir { dir: platform, mode: Mode::Platform, warning: None };
    };""", """    let platform = platform_dir(&env);
    // HORIX's Windows ZIP is compiled as portable, so it needs no marker file beside the EXE.
    // Other native builds retain the upstream marker behaviour.
    let packaged_portable = cfg!(windows) && option_env!("HORIX_PORTABLE") == Some("1");
    let Some((exe_dir, marker)) = exe_dir.and_then(|d| {
        portable_marker(d).map(|m| (d, Some(m))).or_else(|| packaged_portable.then_some((d, None)))
    }) else {
        return DataDir { dir: platform, mode: Mode::Platform, warning: None };
    };"""),
        ("""            let warning =
                format!("portable mode ({} found) but {} isn't writable ({e}); settings are kept in {fallback} instead", marker.display(), data.display());""", """            let source = marker.as_ref().map_or_else(|| "portable Windows build".to_string(), |m| format!("{} found", m.display()));
            let warning =
                format!("portable mode ({source}) but {} isn't writable ({e}); settings are kept in {fallback} instead", data.display());"""),
    ])
    notices = [
        ("HORIX application core — MIT License", root / "LICENSE-MIT"),
        ("Upstream notice", root / "NOTICE"),
        ("Inter font — SIL Open Font License 1.1", root / "assets/fonts/OFL-Inter.txt"),
        ("JetBrains Mono font — SIL Open Font License 1.1", root / "assets/fonts/OFL-JetBrainsMono.txt"),
        ("Lucide icons — ISC License", root / "assets/icons/LICENSE-lucide.txt"),
        ("SCOWL dictionaries", root / "assets/dict/LICENSE-SCOWL.txt"),
    ]
    licence_text = "HORIX OPEN-SOURCE LICENCES AND NOTICES\n\n" + "\n\n".join(
        f"{'=' * 72}\n{title}\n{'=' * 72}\n\n{path.read_text(encoding='utf-8').strip()}"
        for title, path in notices
    ) + "\n"
    (root / "crates/ui-egui/src/horix_licenses.txt").write_text(licence_text, encoding="utf-8")
    # (About's Licenses tab shows it: links().)
    # PhotoCraft 0.20 keeps the app id in the UI crate (os_window.rs), for its extra windows too.
    edit(root, "crates/ui-egui/src/os_window.rs", [
        ('pub const APP_ID: &str = "ai.storyteller.photocraft";', 'pub const APP_ID: &str = "com.sabergroup.sgps";'),
    ])


# (web_place, File > Place Embedded in the browser, was dropped for 0.20: upstream enables it on
# every platform with a file picker itself, menus/view_cmds/dispatch.rs.)


I18N_PACK_GLOB = "craft-i18n-*-ar.tar.gz"


def i18n(root: Path) -> int:
    """Interface translations, Arabic and English only (Saber Group's decision of 2026-11-11).

    PhotoCraft 0.21+ keeps its catalogs outside the source tree, in storytold/craft-i18n at the commit
    named in craft-i18n.rev, and embeds them from CRAFT_I18N_DIR (without it the interface is English
    only). HORIX embeds only Arabic: archive/photocraft/craft-i18n-<rev>-ar.tar.gz holds that
    commit's locales/ar/{common,photocraft}.tsv (tools/pack_i18n.sh makes it), unpacked to
    <tree>/.craft-i18n, where build.rs now looks when CRAFT_I18N_DIR is unset. Their rows get the
    same HORIX rename as the code, and the rows of the removed ArtCraft / Discord items go. The
    HORIX's own strings get their Arabic from i18n/ar-extra.tsv. The
    language registry offers English and Arabic only, so Preferences lists just those two; the
    other translations stay in craft-i18n, untouched, for the day they are wanted."""
    rev = (root / "craft-i18n.rev").read_text(encoding="utf-8").strip()
    packs = sorted((HERE.parent.parent / "archive" / "photocraft").glob(I18N_PACK_GLOB))
    pack = next((p for p in packs if p.name == f"craft-i18n-{rev[:8]}-ar.tar.gz"), None)
    if pack is None:
        sys.exit(f"rebrand: craft-i18n.rev is {rev}, but archive/photocraft has no craft-i18n-{rev[:8]}-ar.tar.gz "
                 f"(have: {[p.name for p in packs]}): run apps/sg-ps/tools/pack_i18n.sh {rev}")
    dest = root / ".craft-i18n"
    shutil.rmtree(dest, ignore_errors=True)
    dest.mkdir()
    subprocess.run(["tar", "-xzf", str(pack), "-C", str(dest)], check=True)
    dropped = 0
    for path in dest.glob("locales/*/*.tsv"):
        lines = path.read_text(encoding="utf-8").split("\n")
        keep = [NAME_RE.sub(APP_NAME, l) for l in lines if not re.search(r"ArtCraft|Discord", l)]
        dropped += len(lines) - len(keep)
        path.write_text("\n".join(keep), encoding="utf-8")
    # HORIX's own rows (i18n/ar-extra.tsv), where upstream has none.
    app = dest / "locales/ar/photocraft.tsv"
    have = {tuple(l.split("\t")[:2]) for p in dest.glob("locales/ar/*.tsv") for l in p.read_text(encoding="utf-8").split("\n")}
    extra = [l for l in (HERE / "i18n/ar-extra.tsv").read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")]
    bad = [l for l in extra if len(l.split("\t")) != 3]
    if bad:
        sys.exit(f"rebrand: i18n/ar-extra.tsv: not three columns: {bad}")
    app.write_text(app.read_text(encoding="utf-8").rstrip("\n") + "\n"
                   + "".join(l + "\n" for l in extra if tuple(l.split("\t")[:2]) not in have), encoding="utf-8")
    edit(root, "crates/ui-egui/build.rs", [(
        'match std::env::var_os("CRAFT_I18N_DIR").filter(|d| !d.is_empty()) {',
        'match std::env::var_os("CRAFT_I18N_DIR").filter(|d| !d.is_empty()).or_else(|| {\n'
        '        // HORIX: the Arabic catalogs unpacked next to the sources (rebrand.py, i18n()).\n'
        '        Some(std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../.craft-i18n").into_os_string())\n'
        '    }) {',
    )])
    path = root / "crates/ui-egui/src/i18n.rs"
    text = path.read_text(encoding="utf-8")
    text, n1 = re.subn(r"const LANGUAGE_COUNT: usize = \d+;", "const LANGUAGE_COUNT: usize = 2;", text)
    table = (
        "    LangInfo { code: \"en\", complete_menus: false },\n"
        "    // HORIX is for Arabic and English only (Saber Group, 2026-11-11); see rebrand.py, i18n().\n"
        "    LangInfo { code: \"ar\", complete_menus: true },\n"
    )
    text, n2 = re.subn(
        r"(pub static LANGUAGES: \[LangInfo; LANGUAGE_COUNT\] = \[\n)    LangInfo \{ code: \"en\", complete_menus: false \},\n.*?\n(\];)",
        lambda m: m.group(1) + table + m.group(2),
        text, count=1, flags=re.S)
    if n1 != 1 or n2 != 1:
        sys.exit("rebrand: crates/ui-egui/src/i18n.rs: LANGUAGE_COUNT / LANGUAGES table not found")
    path.write_text(text, encoding="utf-8")
    return dropped


def check(root: Path) -> None:
    """No ArtCraft/Discord string literal may remain in UI code."""
    bad = []
    for path in list(root.glob("crates/ui-egui/src/**/*.rs")) + list(root.glob("apps/photocraft-web/**/*")):
        if not path.is_file() or path.suffix not in {".rs", ".html"}:
            continue
        for n, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
            code = line.split("//")[0] if not line.strip().startswith('"') else line
            if re.search(r'"[^"]*(ArtCraft|artcraft|discord\.gg|storytold|Discord)[^"]*"', code) and "#[test]" not in line:
                bad.append(f"{path.relative_to(root)}:{n}: {line.strip()}")
    # Unit tests inside the files still mention the old links; they are not compiled into the app.
    bad = [b for b in bad if "assert" not in b and "help.discord\", \"https://discord" not in b]
    if bad:
        print("rebrand: remaining brand strings (check they are test-only):\n" + "\n".join(bad))


def selection_quality(root: Path) -> None:
    """Spend more pixels on native Select Subject (the classic fallback when the AI can't load).
    Quick Selection is upstream's rewrite (0.9.0, measured against Photoshop): left as it is."""
    edit(root, "crates/algo/src/segment/subject.rs", [(
        "/// Working-resolution budget (pixels).\npub const WORK_PX: usize = 110_000;",
        "/// The browser keeps the conservative budget; native HORIX resolves finer subject boundaries.\n"
        "#[cfg(target_arch = \"wasm32\")]\n"
        "pub const WORK_PX: usize = 110_000;\n"
        "#[cfg(not(target_arch = \"wasm32\"))]\n"
        "pub const WORK_PX: usize = 220_000;",
    )])


def stability(root: Path) -> None:
    """Crash safety on the web and desktop. (Upstream 0.9 commits an open Free Transform before other
    edits and deletes the layer on Delete, which HORIX used to patch in here.)"""
    # (The web History budget cap HORIX added here, 1536 MB, is upstream's own since 0.20:
    # `WASM_MEMORY_USAGE_CAP_MB` in prefs.rs.)
    edit(root, "crates/engine-core/src/prefs.rs", [
        # Desktop crash recovery loses at most a few minutes of work (since 0.24 the choices are
        # 5, 10, 15, 30 and 60 minutes; a saved 3 reads as 5).
        ("            autosave_minutes: 10,", "            autosave_minutes: 5,"),
    ])
    # (The message a stopped page shows is upstream's own since 0.24, in Arabic: web().)


def version(root: Path) -> None:
    """HORIX's own version (apps/sg-ps/VERSION, e.g. 0.2), with the CI build number as its last
    part (0.2.57), in About, System Info, --version and on the start screen. Every change that
    ships moves VERSION up one step (0.3, 0.4, ...); see CHANGELOG.md."""
    v = (HERE / "VERSION").read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"\d+\.\d+", v):
        sys.exit(f"rebrand: VERSION must look like 0.2, not {v!r}")
    edit(root, "crates/engine-core/src/build_info.rs", [(
        "/// `0.1.0 (3f2a9c1d0, 2026-10-01)`; a dev build",
        f"/// HORIX's version (apps/sg-ps/VERSION); CI adds its build number: `{v}.57`.\n"
        f"pub const HORIX_VERSION: &str = \"{v}\";\n\n"
        "/// `0.2.57`, or `0.2` for a build without a build number.\n"
        "pub fn horix_version() -> String {\n"
        "    match option_env!(\"HORIX_BUILD_NUMBER\").map(str::trim).filter(|s| !s.is_empty()) {\n"
        "        Some(n) => format!(\"{HORIX_VERSION}.{n}\"),\n"
        "        None => HORIX_VERSION.to_string(),\n"
        "    }\n"
        "}\n\n"
        "/// `0.1.0 (3f2a9c1d0, 2026-10-01)`; a dev build",
    ), (
        "        Some(s) => format_long(VERSION, Some(s), build_date()),\n"
        "        None => format_dev(VERSION, CHECKOUT",
        "        Some(s) => format_long(&horix_version(), Some(s), build_date()),\n"
        "        None => format_dev(&horix_version(), CHECKOUT",
    ), (
        # Where the memory-error texts send people for the desktop or 64-bit app.
        'pub const RELEASES: &str = "https://github.com/storytold/photocraft/releases";',
        f'pub const RELEASES: &str = "{DOWNLOADS_PAGE}";',
    )])
    # (The version line on the old start card is gone with the card: HORIX Home shows it.)


def exe_version(root: Path) -> None:
    """HORIX.exe reports the release's version (HORIX_VERSION from desktop/package.sh), not
    PhotoCraft's 0.9.0: HORIX Launcher rolls back a portable install whose exe reports another
    version than the release it downloaded."""
    winres = "    let mut res = winresource::WindowsResource::new();\n"
    edit(root, "apps/photocraft/build.rs", [(winres, winres + """\
    // HORIX: the release's version (HORIX_VERSION, set by desktop/package.sh) as the exe's, which
    // HORIX Launcher checks against the release it installed; PhotoCraft's version otherwise.
    println!("cargo:rerun-if-env-changed=HORIX_VERSION");
    if let Ok(v) = std::env::var("HORIX_VERSION") {
        res.set("ProductVersion", &v).set("FileVersion", &v);
    }
""")])


def no_upstream_updates(root: Path) -> None:
    """PhotoCraft checks GitHub for PhotoCraft releases at every start and from Help > Check for
    Updates, and can replace the running app with one. HORIX's desktop builds are installed and
    updated by HORIX Launcher from HORIX's own releases, so the app has no updater at all: nothing
    is checked at start whatever a preferences file says, the preference is hidden, and Help >
    Check for Updates opens HORIX's downloads page."""
    edit(root, "crates/ui-egui/src/updates_ui.rs", [
        ("""            updater: stable_updater(crate::os_window::selected_identity(), || {
                craft::update::updater::Updater::new(&crate::UPDATE_APP, photocraft_engine::build_info::VERSION)
            }),
""", """            // HORIX: HORIX Launcher installs and updates HORIX; upstream's updater would offer (and
            // install) PhotoCraft's own releases.
            updater: None,
"""),
        ("/// Help ▸ Check for Updates: starts a check whose outcome the result window shows.\n",
         "/// Help ▸ Check for Updates: starts a check whose outcome the result window shows.\n"
         "/// HORIX: not called; the menu item opens the downloads page (links.rs).\n#[allow(dead_code)]\n"),
        ("/// Update checks need a desktop install.\n", "/// Update checks need a desktop install.\n#[allow(dead_code)]\n"),
        ('{ "Update checks are not available here" } else { "Nightly updates are managed by ArtCraft Launcher" }',
         '{ "Update checks are not available here" } else { "HORIX Launcher keeps HORIX up to date" }'),
    ])
    edit(root, "crates/ui-egui/src/menus/invoke.rs", [
        ("""    if id == "help.checkForUpdates" {
        return Some(crate::updates_ui::check(app, ctx, params.clone()));
    }
""", ""),
    ])
    edit(root, "crates/ui-egui/src/links.rs", [
        ('("help.download", DOWNLOAD), ', '("help.download", DOWNLOAD), ("help.checkForUpdates", DOWNLOAD), '),
    ])
    edit(root, "crates/engine-core/src/prefs.rs", [
        ("            automatically_check_updates: true,", "            automatically_check_updates: false,"),
    ])
    edit(root, "crates/ui-egui/src/prefs/prefs_ui/fields.rs", [
        ("""    for path in [
        "interface.theme",
""", """    for path in [
        // HORIX: no update checks (HORIX Launcher updates the app), so no preference for them.
        "general.automaticallyCheckUpdates",
        "interface.theme",
"""),
    ])


def agents(root: Path) -> None:
    """AI agents in the open window: PhotoCraft 0.24 hands the switch to ArtCraft Launcher, which
    HORIX users do not have. HORIX keeps what it had: Preferences > Integrations with Allow Agent
    Control and the Control Port (the framework's page without the launcher's switch), and the
    `--control` launch flags."""
    edit(root, "apps/photocraft/src/main.rs", [
        ("""            // Agents in the open window. Behind the suite's AI-MCP flag the ArtCraft Launcher's
            // switch (Settings › AI agents) is the one consent; without it, as before, a Control
            // Port saved in the preferences.""", """            // Agents in the open window: Allow Agent Control and a Control Port in the preferences
            // (HORIX has no launcher switch for them)."""),
        ("""                app.services.agent_switch = Some(craft::automation::agents::AgentSwitch::watch(photocraft_automation::agent_link::LAUNCHER_APP_ID, {
                    let ctx = cc.egui_ctx.clone();
                    move || ctx.request_repaint()
                }));
""", ""),
    ])
    edit(root, "crates/ui-egui/src/prefs/prefs_ui/agents.rs", [
        # Upstream reads a port as consent only in files older than its switch.
        ("    let legacy = integrations.connect_agents;\n",
         "    // HORIX: the port alone, as the page says (0 = off); Allow Agent Control still decides.\n"
         "    let legacy = integrations.connect_agents || integrations.agents.control_port != 0;\n"),
        ("//! Agents in the open window: the agent link follows Preferences › Integrations and the ArtCraft\n//! Launcher's switch without a restart.",
         "//! Agents in the open window: the agent link follows Preferences › Integrations without a restart."),
    ])


def unfinished_generative_mode(root: Path) -> None:
    """PhotoCraft 0.24 gave the Remove tool a "Generative AI mode" button whose only working choice
    is Off (no generative fill is wired up): hidden until it does something."""
    edit(root, "crates/ui-egui/src/tools/retouch_ui/bar/heal.rs", [
        ("    Divider::vertical().show(ui);\n    generative_mode(ui, app);\n",
         "    Divider::vertical().show(ui);\n"
         "    if GENERATIVE_MODE {\n        generative_mode(ui, app);\n    }\n"),
        ("/// Whether the Remove tool's Generative AI mode popup is open,",
         "/// HORIX: the Generative AI mode button stays hidden while no generative fill exists behind it.\n"
         "const GENERATIVE_MODE: bool = false;\n\n"
         "/// Whether the Remove tool's Generative AI mode popup is open,"),
    ])


def profile_names(root: Path) -> None:
    """The built-in ICC profiles come from craft-libs since 0.24 (craft-cms), named after PhotoCraft
    ("PhotoCraft Coated CMYK (...)", the default CMYK profile). Their names are changed where they
    are shown: the status bar, New Document and the profile questions. The profiles themselves, and
    what files embed, keep the library's names."""
    edit(root, "crates/ui-egui/src/panels/chrome_ui.rs", [
        ('        return crate::i18n::fmt(tl!("Unnamed {mode} profile"), &[("mode", tl!(mode))]);\n    }\n    name.to_owned()\n}\n',
         '        return crate::i18n::fmt(tl!("Unnamed {mode} profile"), &[("mode", tl!(mode))]);\n    }\n    shown_profile_name(name)\n}\n\n'
         "/// A colour profile's name as HORIX shows it: craft-cms names its own profiles after its first app.\n"
         'pub(crate) fn shown_profile_name(name: &str) -> String {\n    name.replace(concat!("Photo", "Craft"), "HORIX")\n}\n'),
    ])
    edit(root, "crates/ui-egui/src/dialogs/open_prompt.rs", [
        ('let text = |key: &str| q.get(key).and_then(Value::as_str).unwrap_or("?").to_owned();',
         'let text = |key: &str| crate::panels::chrome_ui::shown_profile_name(q.get(key).and_then(Value::as_str).unwrap_or("?"));'),
    ])
    edit(root, "crates/ui-egui/src/dialogs/new_doc_ui.rs", [
        ("ColorProfiles::new(*dialog_mode, app.session.color().working(*mode).description.clone(), others)",
         "ColorProfiles::new(*dialog_mode, crate::panels::chrome_ui::shown_profile_name(&app.session.color().working(*mode).description), others)"),
    ])


def apply_patches(root: Path) -> None:
    """Unified diffs in apps/sg-ps/patches/ (made against the rebranded tree), applied in name order."""
    for diff in sorted((HERE / "patches").glob("*.diff")):
        # Normalise line endings (a Windows checkout may hand us CRLF) and apply from stdin, so the
        # patch is read the same everywhere.
        data = diff.read_bytes().replace(b"\r\n", b"\n")
        # The work dir may sit inside another git repository (CI builds in .sgps-build/ of this
        # repo). There `git apply` resolves the paths against that repository's root and silently
        # skips every file outside the current directory, i.e. all of them. The ceiling stops git
        # from finding the outer repository, and --verbose lets a skipped file fail the build.
        env = {**os.environ, "GIT_CEILING_DIRECTORIES": str(Path(root).resolve().parent)}
        r = subprocess.run(["git", "apply", "--verbose", "--whitespace=nowarn", "-p1", "-"], cwd=root, input=data, capture_output=True, env=env)
        err = r.stderr.decode(errors="replace")
        if r.returncode != 0 or "Skipped patch" in err:
            sys.exit(f"rebrand: patch {diff.name} does not apply:\n{err}")
        print(f"rebrand: applied {diff.name}")


def home(root: Path) -> None:
    """HORIX Home, the start screen the HORIX family shares (apps/horix-common/home/); patches/
    80-horix-home.diff shows it."""
    sys.path.insert(0, str(HERE.parent / "horix-common"))
    import horix_rebrand as hx

    hx.install_home(root, HERE, (HERE / "VERSION").read_text(encoding="utf-8").strip())


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = Path(sys.argv[1]).resolve()
    if not (root / "crates/ui-egui/src/links.rs").is_file():
        sys.exit(f"rebrand: {root} is not a PhotoCraft source tree")
    links(root)
    menus(root)
    title_bar(root)
    logo(root)
    theme(root)
    better_select_subject(root)
    web(root)
    web_page_behaviour(root)
    device_fonts(root)
    n = rename_everywhere(root)
    i18n(root)
    desktop(root)
    selection_quality(root)
    stability(root)
    version(root)
    exe_version(root)
    no_upstream_updates(root)
    agents(root)
    unfinished_generative_mode(root)
    profile_names(root)
    home(root)
    apply_patches(root)
    check(root)
    print(f"rebrand: done ({n} name replacements)")


if __name__ == "__main__":
    main()
