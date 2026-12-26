//! HORIX: who the update notifications are from, on Windows.
//!
//! Windows drops a toast, without an error, when its AppUserModelID isn't registered. Upstream's
//! MSI registers it with its Start Menu shortcut, which HORIX doesn't ship, so the launcher
//! registers itself for this user at every start. That also reaches copies that updated themselves.

use std::path::Path;

/// Registers `app_id` as `name`, with `icon_png` (kept in `data`) beside its notifications.
#[cfg(windows)]
pub fn register(app_id: &str, name: &str, icon_png: &[u8], data: &Path) -> Result<(), String> {
    use winreg::RegKey;
    use winreg::enums::HKEY_CURRENT_USER;
    let (key, _) = RegKey::predef(HKEY_CURRENT_USER)
        .create_subkey(format!(r"Software\Classes\AppUserModelId\{app_id}"))
        .map_err(|e| format!("couldn't register for notifications ({e})"))?;
    key.set_value("DisplayName", &name).map_err(|e| format!("couldn't register for notifications ({e})"))?;
    // The name is what makes them show; without the icon they are only plainer.
    let icon = data.join("notification-icon.png");
    crate::paths::write_atomic(&icon, icon_png)?;
    key.set_value("IconUri", &icon.display().to_string()).map_err(|e| format!("couldn't set the notification icon ({e})"))
}

/// Other systems need no registration.
#[cfg(not(windows))]
pub fn register(_app_id: &str, _name: &str, _icon_png: &[u8], _data: &Path) -> Result<(), String> {
    Ok(())
}
