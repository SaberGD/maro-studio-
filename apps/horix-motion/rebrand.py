"""Apply the HORIX desktop skin to a fresh pinned EffectCraft checkout."""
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
app = root / 'apps/effectcraft'
assets = root / 'assets/app-icon'
for size in (128, 256):
    shutil.copyfile(icons / f'icon-{size}.png', assets / f'hicolor/{size}x{size}/apps/ai.storyteller.effectcraft.png')
shutil.copyfile(icons / 'icon-512.png', assets / 'effectcraft-macos-512.png')
shutil.copyfile(icons / 'icon.ico', assets / 'effectcraft.ico')

def replace(path, old, new):
    text = path.read_text(encoding='utf8')
    if old not in text:
        raise ValueError(f'{path}: missing {old}')
    path.write_text(text.replace(old, new), encoding='utf8')

replace(ui/'header.rs', '../../../docs/brand/artcraft-mark.png',
        '../../../assets/app-icon/hicolor/128x128/apps/ai.storyteller.effectcraft.png')
replace(app/'src/main.rs','stable_services() && startup_update_check(control_port)', 'false')
updates = ui/'updates_ui.rs'
body = updates.read_text(encoding='utf8')
replace(updates, body[body.index('    // A Nightly session'):body.index('\n}',body.index('    // A Nightly session'))],
        '    app.ui.status = "HORIX Motion preview • Saber Group • horix.si".into();')
replace(app/'build.rs','"effectcraft.exe"', '"HorixMotion.exe"')
replace(app/'build.rs','"effectcraft"', '"HorixMotion"')
for path in [ui/'channel.rs',app/'src/profile_root.rs',app/'src/appimage.rs']:
    replace(path,'ai.storyteller.effectcraft','com.sabergroup.horixmotion')
dirs = root/'crates/host/src/app_dirs.rs'
replace(dirs,'EffectCraftData','HORIX-Motion-Data')
replace(dirs,'join("effectcraft")','join("horix-motion")')

links = root/'crates/engine/src/home/links.rs'
replace(links,'https://discord.gg/artcraft',hx.FACEBOOK)
replace(links,'https://getartcraft.com/apps/effectcraft',hx.DOWNLOADS_PAGE)
replace(links,'"https://getartcraft.com"',f'"{hx.SABER_SITE}"')
replace(links,'https://github.com/storytold/effectcraft','https://github.com/SaberGD/maro-studio-')
replace(links,links.read_text(encoding='utf8').split('pub const SIBLINGS:')[1].split(';')[0],
        ' &[(&str, &str)] = &[("HORIX","photocraft"),("HORIX Vectors","vectorcraft"),("HORIX Light","lightcraft"),("HORIX Layout","designcraft")]')
replace(links,'https://getartcraft.com/apps/{slug}', 'https://horix.si/#{slug}')
replace(links,'https://github.com/storytold/{slug}', 'https://github.com/SaberGD/maro-studio-#{slug}')
replace(ui/'panels/dialogs.rs','Part of the ArtCraft family of creative apps.', 'By Saber Group. Based on EffectCraft 0.27.0.')
for path in [*ui.rglob('*.rs'), *app.rglob('*.rs'), links, dirs]:
    text = path.read_text(encoding='utf8')
    branded = re.sub(r'(?<!The )(?<!Based on )\bEffectCraft\b', 'HORIX Motion', text)
    for old, new in [('Join the ArtCraft Discord','Saber Group on Facebook'),
                     ('ArtCraft website','Saber Group Academy'),('More ArtCraft apps','More HORIX apps'),
                     ('on getartcraft.com','on horix.si')]:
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

# Only edit the built-in composition, never the contents of user projects.
demo = root / 'crates/engine/src/home/demo.rs'
replace(demo, 'EffectCraft Intro', 'HORIX Motion Intro')
replace(demo, 'Built with EffectCraft', 'Saber Group')
replace(demo, '"EFFECTCRAFT"', '"HORIX MOTION"')
replace(demo, 'size: 148.0', 'size: 130.0')
replace(ui/'header.rs', 'tr("Discord")', 'tr("Saber Group")')
replace(ui/'header.rs', 'Join the ArtCraft community on Discord', 'Saber Group on Facebook')
for path in (ui/'header.rs', ui/'panels/home.rs'):
    replace(path, '0x58, 0x65, 0xf2', '0xd6, 0x3c, 0x32')
