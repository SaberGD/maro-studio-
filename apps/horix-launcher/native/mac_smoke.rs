//! CI: installs a published HORIX disk image exactly as the launcher does on a Mac.
//!
//! mac_smoke <app id> <version> <file.dmg> <destination folder>

fn main() -> Result<(), String> {
    #[cfg(target_os = "macos")]
    {
        use artcraft_launcher_core::release::Release;
        use artcraft_launcher_core::{CraftApp, version};
        use artcraft_launcher_native::install::macos::{Expect, install_dmg};
        use artcraft_launcher_native::paths::Paths;
        use std::path::Path;

        let args: Vec<String> = std::env::args().skip(1).collect();
        let [id, want, dmg, dest] = args.as_slice() else { return Err("usage: mac_smoke <id> <version> <dmg> <folder>".into()) };
        let app = CraftApp::by_id(id).ok_or("no such app")?;
        let release = Release { version: Some(version::parse(want).ok_or("bad version")?), ..Release::default() };
        let dest = Path::new(dest);
        let at = install_dmg(app, Path::new(dmg), None, Some(dest), false, &Paths::under(&dest.join("work")), &Expect::release(&release))?;
        println!("{id} {want}: {}", at.display());
    }
    Ok(())
}
