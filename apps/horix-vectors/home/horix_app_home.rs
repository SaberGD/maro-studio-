//! Horix Vectors' Home screen: the shared HORIX Home (horix_home.rs) with Horix Vectors' names,
//! recent files and commands. It replaces upstream's start screen and covers the window
//! below the app bar, as Photoshop's Home does; closing it leaves the empty workspace.
//! Whether it shows is `menus::home_showing` (patches/80-horix-home.diff).

use crate::VectorcraftApp;
use crate::horix_home as home;
use serde_json::json;

/// Leave Home for the documents, or with none open for the empty workspace: it stays away while the
/// documents are the same, and comes back with the Home button.
pub fn leave(app: &mut VectorcraftApp) {
    app.ui.home = None;
    app.dock_rt.home_left = Some(crate::menus::home_key(app));
}

const TOOLS: &[home::Tool<'static>] = &[
    home::Tool { icon: home::Icon::Pen, title: "Draw with precision", text: "Pen tools, shapes and live corners." },
    home::Tool { icon: home::Icon::Type, title: "Type, including Arabic", text: "Expressive type, on paths or in frames." },
    home::Tool { icon: home::Icon::Files, title: "Open your files", text: "Illustrator, EPS, PDF and SVG." },
];

/// Home over all of `ui`.
pub(crate) fn show(app: &mut VectorcraftApp, ui: &mut egui::Ui) {
    let paths: Vec<String> = if cfg!(target_arch = "wasm32") { Vec::new() } else { crate::io::recent_files(app).iter().take(12).cloned().collect() };
    let recent: Vec<home::Recent> = paths
        .iter()
        .map(|p| {
            let path = std::path::Path::new(p);
            let name = path.file_name().map(|n| n.to_string_lossy().to_string()).unwrap_or_else(|| p.clone());
            let folder = path.parent().map(|d| d.display().to_string()).unwrap_or_default();
            let mut r = home::Recent::new(name, folder);
            r.kind = "Vector document".into();
            r
        })
        .collect();
    let screen = home::Home {
        id: "horix-vectors",
        name: "HORIX Vectors",
        version: "v@HORIX_APP_VERSION@",
        headline: "Make your next mark.",
        kicker: "THE VECTOR STUDIO",
        drop_title: "Drop vector artwork to continue creating",
        drop_icon: home::Icon::Pen,
        formats: "AI / EPS / SVG / PDF",
        new_label: "New file",
        open_label: "Open file",
        new_shortcut: if cfg!(target_os = "macos") { "Cmd N" } else { "Ctrl N" },
        recent_title: "Recent projects",
        recent: &recent,
        tools: TOOLS,
        web: cfg!(target_arch = "wasm32"),
    };
    match home::show(ui, &screen) {
        Some(home::Action::New | home::Action::Tool(0 | 1)) => {
            app.run("file.newDialog", json!({})).ok();
        }
        Some(home::Action::Open | home::Action::Tool(_)) => {
            app.run("file.open", json!({})).ok();
        }
        Some(home::Action::OpenRecent(i)) => {
            if let Some(path) = paths.get(i) {
                let _ = crate::io::open_reporting(app, path);
            }
        }
        Some(home::Action::Workspace) => leave(app),
        Some(home::Action::Url(url)) => app.open_url(&url),
        None => {}
    }
}
