#!/usr/bin/env python3
"""Rebrand an unpacked DesignCraft source tree as Horix Layout (Saber Group).

Usage: python3 -I apps/horix-layout/rebrand.py <path-to-designcraft-source>

Every edit is an exact find/replace that must match, so an upstream change that moves the code
fails loudly here instead of silently shipping the old branding. Run it on a fresh copy of the
source; it is not meant to run twice on the same tree.

What it changes (UI only; licence files stay as the licences require):
  - "DesignCraft" -> "Horix Layout" in every user-visible string and translation.
  - The ArtCraft Discord / website / GitHub links -> Saber Group (Facebook, website, WhatsApp) and
    the HORIX download page; the About window's other apps are the HORIX family.
  - The HORIX falcon in place of the ArtCraft mark (About, start screen), and the HORIX app icon
    (apps/horix-layout/assets/app-icon/) everywhere the app shows or packages its icon.
  - HORIX colours: a theme of its own (theme/horix.json, patches/70-horix-theme.diff) with Horus Ink
    greys, Vision Amber for what is on and Horix Red for primary buttons; it is the default, and
    every theme upstream offers can still be picked.
  - Web page: title, favicon, HORIX loading screen.
  - No update check against upstream's releases: Check for Updates opens the HORIX downloads page.
  - No AI Agents section in Preferences: agents in the open window answer to ArtCraft Launcher.
  - The interface language menu offers English and Arabic only (Saber Group's rule, 2026-11-11).
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "horix-common"))
import horix_rebrand as hx  # noqa: E402

APP_NAME = "Horix Layout"
# The name on the web loading screen (its status line), as the HORIX family writes it.
LOADER_NAME = "HORIX Layout"
# The id Horix Layout has in the shared theme choice (Preferences > Interface shows it as the app's name).
SUITE_ID = "horix-layout"
PRODUCT_LINE = "THE PAGE LAYOUT STUDIO"
CODE = ["crates/**/*.rs", "apps/**/*.rs"]
WEB = "apps/designcraft-web/index.html"
FACEBOOK_SHORT = "facebook.com/sabergroup.academy"
# The HORIX family on the About window: (web address, name, what it is). The descriptions are
# upstream's own translated ones.
FAMILY = [
    ("horix.live", "HORIX", "image editing"),
    ("vectors.horix.live", "Horix Vectors", "vector illustration"),
    ("light.horix.live", "Horix Light", "photo library and raw development"),
]


def links(root: Path) -> None:
    hx.edit(root, "crates/engine/src/links.rs", [
        ('pub const DISCORD: &str = "https://discord.gg/artcraft";', f'pub const DISCORD: &str = "{hx.FACEBOOK}";'),
        ('pub const WEBSITE: &str = "https://getartcraft.com";', f'pub const WEBSITE: &str = "{hx.SABER_SITE}";'),
        ('pub const APP_PAGE: &str = "https://getartcraft.com/apps/designcraft";', f'pub const APP_PAGE: &str = "{hx.DOWNLOADS_PAGE}";'),
        ('pub const GITHUB: &str = "https://github.com/storytold/designcraft";', f'pub const GITHUB: &str = "{hx.WHATSAPP}";'),
        ('pub const ISSUES: &str = "https://github.com/storytold/designcraft/issues";', f'pub const ISSUES: &str = "{hx.WHATSAPP}";'),
        # The links are Saber Group's now, not built from the app's slug.
        ('        assert!(APP_PAGE.ends_with(&format!("/apps/{APP}")));\n        assert!(GITHUB.ends_with(&format!("/storytold/{APP}")));\n        assert!(ISSUES.starts_with(GITHUB));\n',
         '        assert!(APP_PAGE.starts_with("https://"));\n        assert!(ISSUES.starts_with(GITHUB));\n'),
    ])
    # Labels, in the UI, its tests and every translation table alike (the English text is the
    # key). Before rename(), which changes the product name in them.
    hx.replace_everywhere(root, CODE, [
        ("discord.gg/artcraft — help, feedback and show-and-tell", f"{FACEBOOK_SHORT} — courses, help and news"),
        ("Join the ArtCraft Discord", "Saber Group Academy on Facebook"),
        ("Join the ArtCraft community", "Saber Group Academy"),
        ("Join our Discord", "Follow us on Facebook"),
        ("ArtCraft Website", "Saber Group Academy Website"),
        ("ArtCraft App Page", "Download the Desktop App"),
        ("DesignCraft Website", "Download the Desktop App (Windows / Mac)"),
        ("DesignCraft on GitHub", "Contact Us on WhatsApp"),
        ("Part of the ArtCraft suite of open creative tools.", "By Saber Group. Built on open-source software."),
        ("More ArtCraft apps", "The HORIX family"),
        ('("DesignCraft page", "help.appPage"), ("GitHub", "help.github"), ("getartcraft.com", "help.website")',
         '("Desktop app", "help.appPage"), ("WhatsApp", "help.github"), ("Saber Group Academy", "help.website")'),
        ('("DesignCraft page", "appPage"), ("GitHub", "github"), ("getartcraft.com", "website"), ("Report an issue", "issues")',
         '("Desktop app", "appPage"), ("WhatsApp", "github"), ("Saber Group Academy", "website")'),
        ("opens https://discord.gg/artcraft in the browser", f"opens {hx.FACEBOOK} in the browser"),
        ("opens https://getartcraft.com/apps/designcraft", f"opens {hx.DOWNLOADS_PAGE}"),
        ("opens https://github.com/storytold/designcraft", "opens Saber Group's WhatsApp"),
        ('opens https://getartcraft.com"', f'opens {hx.SABER_SITE}"'),
        ("opens https://getartcraft.com/apps/{app} (e.g. photocraft)", "opens the HORIX download page"),
    ])
    translations(root)
    hx.edit(root, "crates/ui-egui/src/about.rs", [
        # The Discord button becomes the Saber Group button, in Horix Red.
        ("pub const DISCORD: Color32 = Color32::from_rgb(0x58, 0x65, 0xf2);", "pub const DISCORD: Color32 = Color32::from_rgb(0xd6, 0x3c, 0x32);"),
        ("pub const BRAND: Color32 = Color32::from_rgb(0x4e, 0x7b, 0xfb);", "pub const BRAND: Color32 = Color32::from_rgb(0xea, 0x99, 0x3f);"),
        # The HORIX falcon (apps/sg-ps/assets/horix-symbol.svg) in place of the ArtCraft mark,
        # centred in a square of its width.
        (f'const MARK_PATH: &str = "{upstream_mark(root)}";', f'const MARK_PATH: &str = "{falcon_path()}";'),
        ("        let k = px as f64 / 136.34;\n        rc.set_transform(kurbo::Affine::scale(k) * kurbo::Affine::translate((10.0, 19.42)));",
         "        let k = px as f64 / 1051.0;\n        rc.set_transform(kurbo::Affine::scale(k) * kurbo::Affine::translate((-345.0, -167.0)));"),
        (sibling_block(root), "pub const SIBLINGS: &[(&str, &str, &str)] = &[\n"
         + "".join(f'    ("{site}", "{name}", "{what}"),\n' for site, name, what in FAMILY) + "];\n"),
        # (v0.23.0: the button is the framework's primary button, whose fill and hover the HORIX theme
        # gives; the Discord button that stood in the application bar is gone upstream.)
        ('                let url = format!("{}/apps/{slug}", links::WEBSITE);\n', '                let url = format!("https://{slug}/");\n'),
    ])
    # help.app opens an app's page on getartcraft.com, which HORIX has one page for.
    hx.edit(root, "crates/ui-egui/src/menus/run.rs", [
        ('                let url = format!("{}/apps/{slug}", designcraft_engine::links::WEBSITE);\n',
         '                let url = designcraft_engine::links::APP_PAGE.to_string();\n'),
    ])
    # designcraft-cli --help ends with the links (a test keeps them equal to links.rs).
    hx.edit(root, "apps/designcraft-cli/src/args.rs", [
        ("Community: https://discord.gg/artcraft  ·  https://getartcraft.com/apps/designcraft  ·  https://github.com/storytold/designcraft\\n",
         f"Community: {hx.FACEBOOK}  ·  {hx.DOWNLOADS_PAGE}  ·  {hx.WHATSAPP}\\n"),
        ("/// Discord, website, app page and GitHub links", "/// Facebook, website, download page and WhatsApp links"),
    ])
    hx.edit(root, "apps/designcraft-cli/tests/it/args.rs", [
        ('long.contains("Community:") && long.contains("discord")', 'long.contains("Community:") && long.contains("facebook.com")'),
    ])
    hx.edit(root, "crates/engine/src/cmd/inspect.rs", [
        ("(ArtCraft Discord, website, DesignCraft page and repository)", "(Saber Group on Facebook, its website, the HORIX download page and WhatsApp)"),
    ])
    # `designcraft-cli links` and the MCP server's instructions name each link.
    hx.edit(root, "apps/designcraft-cli/src/commands.rs", [
        ('"Discord   {DISCORD}\\nWebsite   {WEBSITE}\\nApp page  {APP_PAGE}\\nGitHub    {GITHUB}\\nIssues    {ISSUES}"',
         '"Facebook  {DISCORD}\\nWebsite   {WEBSITE}\\nDownloads {APP_PAGE}\\nWhatsApp  {GITHUB}\\nSupport   {ISSUES}"'),
    ])
    hx.edit(root, "apps/designcraft-cli/tests/it/in_process.rs", [
        ('assert!(out.contains("discord"), "{out}");',
         'assert!(out.contains("facebook.com"), "{out}");'),
    ])
    hx.edit(root, "crates/mcp/src/server.rs", [
        ('Community: {} (Discord), {} (app page), {} (source).',
         'Community: {} (Facebook), {} (downloads), {} (WhatsApp).'),
    ])
    hx.edit(root, "apps/designcraft/build.rs", [('.set("CompanyName", "Learning Machines LLC")', '.set("CompanyName", "Saber Group Academy")')])


TAINTED = re.compile(r"ArtCraft|Discord|discord|getartcraft|GitHub")
STR = r'"(?:[^"\\]|\\.)*"'
# Every label this build wrote: their upstream translations say something else.
RELABELED = {
    "Saber Group Academy", "Saber Group Academy on Facebook", "Saber Group Academy on Facebook…", "Follow us on Facebook",
    f"{FACEBOOK_SHORT} — courses, help and news", "Saber Group Academy Website", "Saber Group Academy Website…",
    "Download the Desktop App", "Download the Desktop App…", "Download the Desktop App (Windows / Mac)",
    "Download the Desktop App (Windows / Mac)…", "Contact Us on WhatsApp", "Contact Us on WhatsApp…",
    "By Saber Group. Built on open-source software.", "The HORIX family", "Desktop app", "WhatsApp",
}
# Arabic for those of them the interface looks up (the app's interface is translated into Arabic).
ARABIC = [
    ("Saber Group Academy", "أكاديمية صابر جروب"),
    ("Saber Group Academy on Facebook", "أكاديمية صابر جروب على فيسبوك"),
    ("Saber Group Academy on Facebook…", "أكاديمية صابر جروب على فيسبوك…"),
    ("Follow us on Facebook", "تابعنا على فيسبوك"),
    (f"{FACEBOOK_SHORT} — courses, help and news", f"{FACEBOOK_SHORT} — كورسات ومساعدة وأخبار"),
    ("Saber Group Academy Website…", "موقع أكاديمية صابر جروب…"),
    ("Download the Desktop App…", "حمّل نسخة الديسكتوب…"),
    ("Download the Desktop App (Windows / Mac)…", "حمّل نسخة الديسكتوب (ويندوز / ماك)…"),
    ("Contact Us on WhatsApp…", "كلّمنا على واتساب…"),
    ("By Saber Group. Built on open-source software.", "من صابر جروب. مبني على برمجيات مفتوحة المصدر."),
    ("The HORIX family", "عائلة HORIX"),
]
# The one menu label upstream's Arabic catalog lacks (other languages keep upstream's translation).
ARABIC_MENU = [("Check for Updates…", "البحث عن تحديثات…")]

# Swedish (new in v0.17.0, whose tests require a Swedish entry for every menu label) for the
# relabeled menu items and the other labels Arabic has.
SWEDISH = [
    ("Saber Group Academy on Facebook…", "Saber Group Academy på Facebook…"),
    ("Follow us on Facebook", "Följ oss på Facebook"),
    (f"{FACEBOOK_SHORT} — courses, help and news", f"{FACEBOOK_SHORT} — kurser, hjälp och nyheter"),
    ("Saber Group Academy Website…", "Saber Group Academys webbplats…"),
    ("Download the Desktop App…", "Ladda ned skrivbordsappen…"),
    ("Download the Desktop App (Windows / Mac)…", "Ladda ned skrivbordsappen (Windows / Mac)…"),
    ("Contact Us on WhatsApp…", "Kontakta oss på WhatsApp…"),
    ("By Saber Group. Built on open-source software.", "Av Saber Group. Byggt på programvara med öppen källkod."),
    ("The HORIX family", "HORIX-familjen"),
]
# Hebrew (new in v0.23.0, with the same test) for the relabeled menu items.
HEBREW = [
    ("Saber Group Academy on Facebook…", "Saber Group Academy בפייסבוק…"),
    ("Saber Group Academy Website…", "אתר Saber Group Academy…"),
    ("Download the Desktop App (Windows / Mac)…", "הורדת יישום שולחן העבודה (Windows / Mac)…"),
    ("Contact Us on WhatsApp…", "צרו קשר ב־WhatsApp…"),
]


def translations(root: Path) -> None:
    """The labels this build replaced keep upstream's translations of the old wording (ArtCraft,
    Discord, GitHub, the app's website): the language catalogs drop those entries (the labels show
    the new English wording), the shared table keeps them with the English text in every column,
    and Arabic, Swedish and Hebrew get their own wording of the new labels."""
    new_keys = RELABELED | {k for k, _ in ARABIC} | {k for k, _ in SWEDISH}
    stale = lambda key, text: key[1:-1] in new_keys or bool(TAINTED.search(text))
    pair = re.compile(rf"[ \t]*\(\s*({STR})\s*,\s*({STR})\s*,?\s*\),[ \t]*\n")
    # The language catalogs (one file per language; the shared table and the tests sit beside
    # them since v0.17.0).
    for path in sorted((root / "crates/ui-egui/src/i18n").glob("*.rs")):
        if path.name in ("table.rs", "tests.rs"):
            continue
        text = path.read_text(encoding="utf-8")
        text = pair.sub(lambda m: "" if stale(m.group(1), m.group(2)) else m.group(0), text)
        path.write_text(text, encoding="utf-8")
    shared = root / "crates/ui-egui/src/i18n/table.rs"  # i18n.rs's TABLE until v0.17.0
    text = shared.read_text(encoding="utf-8")
    entry = re.compile(rf"\(\s*({STR})\s*,\s*\[((?:\s*{STR}\s*,?){{5}})\s*\]\s*,?\s*\)")
    text = entry.sub(lambda m: f"({m.group(1)}, [{', '.join([m.group(1)] * 5)}])" if stale(m.group(1), m.group(2)) else m.group(0), text)
    shared.write_text(text, encoding="utf-8")
    for lang, table in (("ar", ARABIC + ARABIC_MENU), ("sv", SWEDISH), ("he", HEBREW)):
        cat = root / f"crates/ui-egui/src/i18n/{lang}.rs"
        text = cat.read_text(encoding="utf-8")
        end = text.index("\n];", text.index("const TABLE")) + 1
        lines = "".join(f'    ("{k}", "{v}"),\n' for k, v in table)
        cat.write_text(text[:end] + lines + text[end:], encoding="utf-8")


def upstream_mark(root: Path) -> str:
    text = (root / "crates/ui-egui/src/about.rs").read_text(encoding="utf-8")
    m = re.search(r'const MARK_PATH: &str = "([^"]+)";', text)
    if not m:
        hx.fail("crates/ui-egui/src/about.rs: MARK_PATH not found")
    return m.group(1)


def falcon_path() -> str:
    """The falcon's ivory shapes as one SVG path (its eye is drawn over them in the logo)."""
    svg = (hx.REPO / "apps/sg-ps/assets/horix-symbol.svg").read_text(encoding="utf-8")
    paths = re.findall(r'<path fill="#F3EFE8" d="([^"]+)"', svg)
    if len(paths) != 2:
        hx.fail("horix-symbol.svg: expected the falcon's two ivory paths")
    return " ".join(paths)


def sibling_block(root: Path) -> str:
    text = (root / "crates/ui-egui/src/about.rs").read_text(encoding="utf-8")
    start = text.index("pub const SIBLINGS: &[(&str, &str, &str)] = &[\n")
    return text[start:text.index("];\n", start) + 3]


def theme(root: Path) -> None:
    """The HORIX theme. Since v0.23.0 every colour, DesignCraft's own drawing and the framework's
    widgets alike, comes from a Craft theme: Horix Layout brings one of its own (theme/horix.json;
    its colours are filled in here from hx.UI, so the family looks like one program). The accent is
    Vision Amber (on, focus) and Horix Red (filled buttons). patches/70-horix-theme.diff makes it
    the default and lists it with the others in Preferences > Interface and Window > Appearance."""
    values = {name: f"#{value:06x}" for name, value in hx.UI.items()}
    values |= {"AMBER": f"#{hx.AMBER:06x}", "RED": f"#{hx.RED:06x}"}
    text = (HERE / "theme/horix.json").read_text(encoding="utf-8")
    text = re.sub(r"\$(\w+)", lambda m: values[m.group(1)], text)
    (root / "crates/ui-egui/src/horix_theme.json").write_text(text, encoding="utf-8")
    # Its name in the shared theme choice, which Preferences shows ("Apply to"): the host's id, which
    # the framework resolves a theme's own-app colours by, has to be the same.
    hx.edit(root, "crates/ui-egui/src/appearance.rs", [('pub const APP_ID: &str = "designcraft";', f'pub const APP_ID: &str = "{SUITE_ID}";')])
    hx.edit(root, "crates/ui-egui/src/framework_host.rs", [('let info = AppInfo { id: "designcraft", name:', f'let info = AppInfo {{ id: "{SUITE_ID}", name:')])
    # The old brightness levels (which earlier preferences hold, and `window.brightness` still takes):
    # Dark, the darkest, was HORIX's own and the default, and stands for the HORIX theme.
    hx.edit(root, "crates/ui-egui/src/state.rs", [("            brightness: theme::Brightness::MediumDark,", "            brightness: theme::Brightness::Dark,")])
    hx.edit(root, "crates/ui-egui/src/theme.rs", [("pub enum Brightness {\n    Dark,\n    #[default]\n    MediumDark,", "pub enum Brightness {\n    #[default]\n    Dark,\n    MediumDark,")])


def arabic_on_the_web(root: Path) -> None:
    """The web build embeds craft-fonts' Arabic faces too (upstream's embeds only the Japanese and
    Georgian UI faces): the browser has no system fonts to fall back to, so Arabic text in a document would
    show as boxes. The Chinese, Japanese and Korean faces stay out (the wasm's size)."""
    hx.edit(root, "crates/fonts/build.rs", [
        ('        if wasm && !matches!((*family, *style), ("BIZ UDPGothic" | "Noto Sans Georgian", "Regular")) {',
         '        if wasm && !matches!((*family, *style), ("BIZ UDPGothic" | "Noto Sans Georgian", "Regular")) && !scripts.split(\',\').any(|s| s.trim() == "Arab") {'),
    ])
    # ...and they are fallbacks for Arabic text, after the bundled faces, as the Japanese ones are
    # for Japanese (on the desktop the system's fonts cover Arabic too).
    # (fontdb.rs was split in v0.17.0: the database's constructor is fontdb/db.rs; upstream now
    # adds Hebrew and Devanagari faces there too, and Arabic goes after them.)
    hx.edit(root, "crates/fonts/src/fontdb/db.rs", [
        ("        let craft = crate::japanese_document_fonts()\n            .into_iter()\n",
         "        let arabic = crate::CRAFT_FONTS.iter().filter(|f| f.scripts.contains(&\"Arab\"));\n"
         "        let craft = crate::japanese_document_fonts()\n            .into_iter()\n"),
        ("                    .filter_map(|family| crate::CRAFT_FONTS.iter().find(|f| f.family == family && f.style == \"Regular\")),\n"
         "            )\n            .map(|f| f.bytes);",
         "                    .filter_map(|family| crate::CRAFT_FONTS.iter().find(|f| f.family == family && f.style == \"Regular\")),\n"
         "            )\n            .chain(arabic)\n            .map(|f| f.bytes);"),
    ])
    # ...which upstream's test of the database's exact faces has to expect.
    hx.edit(root, "crates/fonts/src/fontdb/scoped.rs", [
        ('        let admitted = assert_canonical_script_fonts(&db, &scope, latin.id());\n',
         '        let mut admitted = assert_canonical_script_fonts(&db, &scope, latin.id());\n        // Horix Layout: the Arabic faces follow them (every named weight of the variable font).\n        let arabic = crate::CRAFT_FONTS.iter().filter(|font| font.scripts.contains(&"Arab"));\n        admitted.extend(arabic.flat_map(|font| enumerate_faces(font.bytes)).map(|(_, family, style, _)| (family, style)));\n        assert_script_face_registered(&db, &scope, "Noto Sans Arabic", crate::CRAFT_FONTS.iter().find(|font| font.family == "Noto Sans Arabic").unwrap().bytes);\n'),
    ])
    # Upstream's test takes an installed "Noto Sans Arabic" for the interface: here that name is the
    # bundled face added above, which the interface leaves to craft-fonts, so the test takes
    # another family of the same list.
    hx.edit(root, "crates/ui-egui/src/theme.rs", [
        ('[("Geeza Pro", &[\'a\'][..]), ("Noto Sans Arabic", &chars[..])]', '[("Geeza Pro", &[\'a\'][..]), ("Noto Naskh Arabic", &chars[..])]'),
        ('("Arab", "Noto Sans Arabic"));', '("Arab", "Noto Naskh Arabic"));'),
        ('[0], "system-Noto Sans Arabic");', '[0], "system-Noto Naskh Arabic");'),
    ])


def arabic_text(root: Path) -> None:
    """Arabic letters the applied font lacks are always drawn from a font that has them (Noto Sans
    Arabic on the web, the system's on the desktop), whatever Preferences › Composition › Draw
    Missing Glyphs from Fallback Fonts says: that preference is off in new documents (as in
    InDesign), and Arabic text would otherwise be a row of boxes in the default Source Serif."""
    hx.edit(root, "crates/compose/src/shape.rs", [
        ("    let fallback = |c: char| {\n"
         "        if auto_leading.glyph_fallback {\n"
         "            db.fallback_for_styled(c, primary.id(), lang, prefer_sans).unwrap_or_else(|| primary.clone())\n"
         "        } else {\n"
         "            primary.clone()\n"
         "        }\n"
         "    };",
         "    let fallback = |c: char| {\n"
         "        let arabic = matches!(c as u32, 0x0600..=0x06FF | 0x0750..=0x077F | 0x0870..=0x08FF | 0xFB50..=0xFDFF | 0xFE70..=0xFEFF);\n"
         "        if auto_leading.glyph_fallback || arabic {\n"
         "            db.fallback_for_styled(c, primary.id(), lang, prefer_sans).unwrap_or_else(|| primary.clone())\n"
         "        } else {\n"
         "            primary.clone()\n"
         "        }\n"
         "    };"),
    ])


def web(root: Path) -> None:
    icons = HERE / "assets/app-icon"
    # HORIX's loading screen (horix_rebrand.horix_loader), with this app's badge beside the logo.
    loading, loader_css, loader_script = hx.horix_loader(
        LOADER_NAME, PRODUCT_LINE, box="designcraft_loading", stalled="designcraft_stalled", status="horix_loading_text", badge=hx.icon_badge(HERE))
    hx.edit(root, WEB, [
        ("<title>DesignCraft</title>", f'<title>{APP_NAME}</title>\n  <link rel="icon" href="{hx.favicon_data_uri(icons)}">\n  <meta name="theme-color" content="#141314">'),
        ("background: #262626;", "background: #0E0E0F;"),
        ("      color: #b8b8b8; font: 14px system-ui, sans-serif; pointer-events: none; }",
         "      color: #96969E; font: 14px system-ui, sans-serif; pointer-events: none; background: #0E0E0F; }\n" + loader_css),
        ('<div id="designcraft_loading">Loading DesignCraft&hellip;</div>', f'<div id="designcraft_loading">\n    {loading}\n  </div>'),
        ("</body>", loader_script + "</body>"),
    ])


def updates(root: Path) -> None:
    """Upstream's updater (craft-update, new since v0.12.0) checks DesignCraft's own GitHub
    releases at start and can install them over the app: Horix Layout takes its new versions from
    the HORIX downloads page instead. No check at start, and Help > Check for Updates opens the
    downloads page (links::APP_PAGE), as Horix Vectors does."""
    hx.edit(root, "apps/designcraft/src/main.rs", [
        ("                    app.set_startup_update_check(true);\n",
         "                    // Horix Layout: no check of upstream's releases (Help > Check for Updates opens the HORIX downloads page).\n"
         "                    app.set_startup_update_check(false);\n"),
    ])
    hx.edit(root, "crates/ui-egui/src/menus/run.rs", [
        ('        "help.checkForUpdates" => crate::updates_ui::check(app),\n',
         '        "help.checkForUpdates" => {\n'
         "            let url = designcraft_engine::links::APP_PAGE.to_string();\n"
         "            app.ui.pending_urls.push(url.clone());\n"
         '            Ok(json!({"url": url}))\n        }\n'),
    ])
    hx.edit(root, "crates/ui-egui/src/updates_ui.rs", [
        ("pub(crate) fn check(app: &mut DesignApp)",
         "#[allow(dead_code)] // Horix Layout: Help > Check for Updates opens the HORIX downloads page.\npub(crate) fn check(app: &mut DesignApp)"),
    ])


def agents(root: Path) -> None:
    """AI agents in the open window (v0.23.0) answer to a switch in Preferences or in ArtCraft
    Launcher, which HORIX users do not have: they are not connected, so Preferences has no AI Agents
    section. `--control` and designcraft-cli work as before."""
    hx.edit(root, "apps/designcraft/src/main.rs", [
        ("                if !nightly {\n                    app = app.with_agents(agents(&cc.egui_ctx, control_port));\n                }\n",
         "                // Horix Layout: agents in the open window are not offered.\n"),
        ("fn agents(ctx: &egui::Context, control_port: Option<u16>)",
         "#[allow(dead_code)] // Horix Layout: not started (see where the window is built).\nfn agents(ctx: &egui::Context, control_port: Option<u16>)"),
    ])
    hx.edit(root, "crates/ui-egui/src/menus/run.rs", [
        ("this window doesn't take agents: the ArtCraft Launcher lets agents into a Stable DesignCraft window", "this window doesn't take agents"),
    ])
    # What designcraft-cli's MCP server says when a tool needs the window.
    hx.edit(root, "crates/mcp/src/headless.rs", [
        ("it needs the open DesignCraft window: open DesignCraft and turn on the ArtCraft \\\nLauncher's Settings › AI agents switch, then run plain `designcraft-cli mcp`",
         "it needs an open DesignCraft window: start DesignCraft with `--control PORT`, then run `designcraft-cli mcp --connect PORT`"),
        ("this session has no DesignCraft window: open DesignCraft and turn on the ArtCraft \\\nLauncher's Settings › AI agents switch, or start `designcraft-cli mcp --when-closed launch`",
         "this session has no DesignCraft window: start DesignCraft with `--control PORT`, then run `designcraft-cli mcp --connect PORT`"),
    ])
    hx.edit(root, "crates/mcp/src/tools.rs", [
        ("(plain `designcraft-cli mcp` while the ArtCraft Launcher's AI agents switch lets agents in)", "(started with `--control PORT`; then `designcraft-cli mcp --connect PORT`)"),
    ])
    hx.edit(root, "crates/mcp/src/tests.rs", [
        ('text_of(&r).contains("AI agents switch")', 'text_of(&r).contains("--control PORT")'),
    ])


def languages(root: Path) -> None:
    """Saber Group's rule (2026-11-11): HORIX is for Arabic and English speakers. The interface
    language menu (Preferences > General > Interface Language) offers English and the Arabic
    interface only; upstream's other translations stay in the code, hidden (`LANGUAGES` and the
    `app.language` command still know them), so every upgrade stays a small diff."""
    hx.edit(root, "crates/ui-egui/src/i18n.rs", [
        ("        .filter(|(code, _)| !code.is_empty())\n        .chain(SHARED_LANGUAGES.iter().copied().filter(|(code, _)| include_turkish || *code != \"tr\"))\n        .collect();\n",
         "        .chain(SHARED_LANGUAGES.iter().copied().filter(|(code, _)| include_turkish || *code != \"tr\"))\n"
         "        // Horix Layout: English (first) and Arabic only; the other catalogs stay in the code.\n"
         '        .filter(|(code, _)| *code == "ar")\n'
         "        .collect();\n"),
        ("    fn picker_lists_english_first_then_names_alphabetically() {\n"
         "        let order = picker_languages();\n"
         '        assert_eq!(order.first(), Some(&("", "English")));\n'
         "        assert_eq!(order.len(), LANGUAGES.len() + usize::from(active_turkish_catalog().is_some()));\n"
         "        let keys: Vec<String> = order[1..].iter().map(|(_, name)| name_sort_key(name)).collect();\n"
         '        assert!(keys.windows(2).all(|w| w[0] <= w[1]), "{keys:?}");\n'
         '        let pos = |code: &str| order.iter().position(|(c, _)| *c == code).unwrap_or(usize::MAX);\n'
         '        assert!(pos("cs") < pos("de"), "Čeština sorts under C");\n'
         '        assert!(pos("pl") < pos("ru"), "Latin names come before Cyrillic");\n'
         '        assert!(pos("ru") < pos("ja"), "Cyrillic names come before CJK");\n'
         "    }\n",
         "    fn picker_lists_english_and_arabic_only() {\n"
         "        // Horix Layout: the menu offers English and Arabic; the other catalogs are still there.\n"
         '        assert_eq!(picker_languages(), vec![("", "English"), ("ar", "العربية")]);\n'
         '        assert_eq!(picker_languages_with(true), picker_languages());\n'
         '        assert!(LANGUAGES.iter().any(|(code, _)| *code == "de"));\n'
         "    }\n"),
        # Turkish, when its catalog is embedded, is a supported language the picker still hides.
        ("            let order = picker_languages();\n"
         '            assert!(order.contains(&("tr", "Türkçe")));\n'
         '            let pos = |code: &str| order.iter().position(|(c, _)| *c == code).unwrap_or(usize::MAX);\n'
         '            assert!(pos("sv") < pos("tr") && pos("tr") < pos("ru"));\n',
         '            assert!(!picker_languages().contains(&("tr", "Türkçe")), "Horix Layout offers English and Arabic only");\n'),
    ])
    hx.edit(root, "crates/ui-egui/src/menus/tests.rs", [
        ('        assert!(crate::i18n::picker_languages().iter().any(|(c, _)| *c == "tr"));\n',
         '        assert!(!crate::i18n::picker_languages().iter().any(|(c, _)| *c == "tr"), "Horix Layout offers English and Arabic only");\n'),
    ])
    # The Preferences test that picks a language picks Arabic (not German, which the menu hides).
    hx.edit(root, "crates/ui-egui/src/dialogs/preferences.rs", [
        ('        pick(&mut h, "Interface Language", "Deutsch");\n'
         '        assert_eq!(h.state().ui.language, "de", "a pick takes effect at once");\n',
         '        pick(&mut h, "Interface Language", "العربية");\n'
         '        assert_eq!(h.state().ui.language, "ar", "a pick takes effect at once");\n'),
        ('        assert!(shows(&h, crate::i18n::tr("de", "Interface Language")), "the form reads in German");\n'
         '        click(&mut h, Role::Button, crate::i18n::tr("de", "Cancel").trim());\n',
         '        assert!(shows(&h, crate::i18n::tr("ar", "Interface Language")), "the form reads in Arabic");\n'
         '        click(&mut h, Role::Button, crate::i18n::tr("ar", "Cancel").trim());\n'),
    ])


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = Path(sys.argv[1]).resolve()
    if not (root / "crates/engine/src/links.rs").is_file() or not (root / "apps/designcraft").is_dir():
        sys.exit(f"rebrand: {root} is not a DesignCraft source tree")
    links(root)
    theme(root)
    arabic_on_the_web(root)
    arabic_text(root)
    web(root)
    updates(root)
    agents(root)
    languages(root)
    hx.exe_version(root, "apps/designcraft/build.rs")
    n = hx.rename(root, CODE + [WEB], "DesignCraft", APP_NAME)
    icons = hx.replace_icons(root, HERE / "assets/app-icon", "assets/app-icon")
    # One HORIX tile stands in for upstream's stable and nightly ones (HORIX has no nightly).
    hx.edit(root, "crates/ui-egui/src/chrome/tests.rs", [
        ('    assert_ne!(stable_edge, nightly_edge, "stable and nightly tiles must keep distinct background fields");\n',
         '    assert_eq!(stable_edge, nightly_edge, "Horix Layout has one tile for every channel");\n'),
    ])
    hx.check_no_upstream_brand(root, CODE + [WEB], allowed=[])
    # HORIX Home, the start screen the family shares (patches/80-horix-home.diff shows it).
    hx.install_home(root, HERE, (HERE / "VERSION").read_text(encoding="utf-8").strip())
    hx.apply_patches(root, HERE / "patches")
    print(f"rebrand: done ({n} name replacements, {icons} icons)")


if __name__ == "__main__":
    main()
