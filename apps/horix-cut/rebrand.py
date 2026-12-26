"""HORIX Cut desktop and web. Run once against FilmCraft v0.21.1."""
from pathlib import Path
import re
import shutil
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / 'horix-common'))
import horix_rebrand as hx

root = Path(sys.argv[1]).resolve()
icons = here / 'assets/app-icon'
ui = root / 'crates/ui-egui/src'
app = root / 'apps/filmcraft'
web = root / 'apps/filmcraft-web'
assets = root / 'assets/app-icon'
for size in (128, 256):
    shutil.copyfile(icons / f'icon-{size}.png', assets / f'hicolor/{size}x{size}/apps/ai.storyteller.filmcraft.png')
shutil.copyfile(icons / 'icon-512.png', assets / 'filmcraft-macos-512.png')
shutil.copyfile(icons / 'icon.ico', assets / 'filmcraft.ico')
shutil.copyfile(icons / 'icon-128.png', web/'web/favicon.png')
for name in ('light', 'dark'):
    shutil.copyfile(here/f'assets/{name}.png', assets/f'{name}.png')

def replace(path, old, new):
    text = path.read_text(encoding='utf8')
    if old not in text:
        raise ValueError(f'{path}: missing {old}')
    path.write_text(text.replace(old, new), encoding='utf8')

replace(ui/'brand.rs','docs/brand/artcraft-logo-white.png','assets/app-icon/dark.png')
replace(ui/'brand.rs','docs/brand/artcraft-logo.png','assets/app-icon/light.png')
replace(app/'src/main.rs','app.set_startup_update_check(session_notice.is_none());','app.disable_updates();')
replace(app/'build.rs','"filmcraft.exe"', '"horix-cut.exe"')
replace(app/'build.rs','"filmcraft"', '"horix-cut"')
replace(ui/'os_window.rs','ai.storyteller.filmcraft','com.sabergroup.horixcut')
links = ui/'links.rs'
replace(links,'https://discord.gg/artcraft',hx.FACEBOOK)
replace(links,'https://getartcraft.com/apps/filmcraft','https://cut.horix.live/')
replace(links,'"https://getartcraft.com"',f'"{hx.SABER_SITE}"')
replace(links,'https://github.com/storytold/filmcraft','https://github.com/SaberGD/maro-studio-')
for path in [*ui.rglob('*.rs'), *app.rglob('*.rs'),web/'web/index.html',root/'crates/engine/src/autosave.rs']:
    text = path.read_text(encoding='utf8')
    branded = re.sub(r'(?<!the )(?<!The )\bFilmCraft\b', 'HORIX Cut', text)
    for old,new in [('Join the ArtCraft Discord','Saber Group on Facebook'),
                    ('ArtCraft Launcher','HORIX Launcher'),('ArtCraft website','Saber Group Academy'),
                    ('"Discord"', '"Saber Group"'),('0x58, 0x65, 0xf2','0xd6, 0x3c, 0x32')]:
        branded = branded.replace(old,new)
    if branded != text:
        path.write_text(branded, encoding='utf8')
theme = ui/'theme.rs'
text = theme.read_text(encoding='utf8')
colors = dict(app_bg=hx.UI['canvas'], header_bg=hx.UI['chrome'], panel_bg=hx.UI['card'],
              accent=hx.AMBER, focus=hx.AMBER, accent_hover=0xFFB763, text=hx.IVORY,
              tab_text_active=hx.IVORY, hover=hx.UI['hover'], pressed=hx.UI['pressed'],
              field_bg=hx.UI['field'])
for key, rgb in colors.items():
    text, n = re.subn(rf'(?m)^            {key}: Color32::from_rgb\([^)]+\)',
                      f'            {key}: Color32::from_rgb({rgb>>16}, {(rgb>>8)&255}, {rgb&255})',text,count=1)
    if not n:
        raise ValueError(key)
theme.write_text(text, encoding='utf8')
replace(root/'crates/engine/src/demo.rs', 'FilmCraft – Demo Project', 'HORIX Cut – Demo Project')
replace(root/'crates/engine/src/settings/prefs.rs', '#2f6bdf', '#ea993f')
replace(ui/'header.rs', 'if resp.hovered() { t.accent_hover } else { t.accent }',
        'if resp.hovered() { Color32::from_rgb(188, 50, 42) } else { Color32::from_rgb(214, 60, 50) }')
