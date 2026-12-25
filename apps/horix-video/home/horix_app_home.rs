//! Horix Video's Home screen: the shared HORIX Home (horix_home.rs) with Horix Video's names,
//! recent projects and commands. It shows at start over an empty project and from the header's Home
//! button, and covers the window below the header. It steps aside by itself as soon as a
//! project opens or media is imported, however that happened (a menu, a dropped file, an agent).

use std::cell::Cell;

use crate::FilmcraftApp;
use crate::horix_home as home;
use crate::state::Mode;
use serde_json::json;

/// The open document and how many items it has: a change means there is something to edit.
type Key = (u64, usize);

#[derive(Clone, Copy, PartialEq)]
enum State {
    /// Nothing drawn yet: Home shows if the app opened with an empty project.
    Start,
    Shown(Key),
    Hidden,
}

thread_local! {
    static STATE: Cell<State> = const { Cell::new(State::Start) };
}

fn key(app: &FilmcraftApp) -> Key {
    (app.session.document_epoch, app.session.project.items.len())
}

/// Whether Home covers the workspace in this frame.
pub fn showing(app: &FilmcraftApp) -> bool {
    let now = key(app);
    match STATE.get() {
        State::Start if app.session.path.is_none() && now.1 == 0 && app.dialog.is_none() => {
            STATE.set(State::Shown(now));
            true
        }
        State::Shown(since) if since == now => true,
        State::Hidden => false,
        State::Start | State::Shown(_) => {
            STATE.set(State::Hidden);
            false
        }
    }
}

/// The header's Home button.
pub fn toggle(app: &FilmcraftApp) {
    STATE.set(if matches!(STATE.get(), State::Shown(_)) { State::Hidden } else { State::Shown(key(app)) });
}

/// Back to the workspace (a mode tab, a mode command).
pub fn leave() {
    STATE.set(State::Hidden);
}

const TOOLS: &[home::Tool<'static>] = &[
    home::Tool { icon: home::Icon::Upload, title: "Import footage", text: "Video, audio and stills from your computer." },
    home::Tool { icon: home::Icon::Sliders, title: "New sequence", text: "Pick the size and frame rate, then cut." },
    home::Tool { icon: home::Icon::Sparkles, title: "Try the demo project", text: "A ready cut with titles, effects and music." },
];

pub fn show(app: &mut FilmcraftApp, ui: &mut egui::Ui) {
    let ctx = ui.ctx().clone();
    let web = cfg!(target_arch = "wasm32");
    let paths: Vec<String> = if web { Vec::new() } else { app.session.prefs.general.recent_projects.iter().take(12).cloned().collect() };
    let recent: Vec<home::Recent> = paths
        .iter()
        .map(|p| {
            let folder = std::path::Path::new(p).parent().map(|d| d.display().to_string()).unwrap_or_default();
            let mut r = home::Recent::new(crate::menus::recent_name(p), folder);
            r.kind = "Video project".into();
            r.badge = "VIDEO".into();
            r
        })
        .collect();
    let screen = home::Home {
        id: "horix-video",
        name: "HORIX Video",
        version: "v@HORIX_APP_VERSION@",
        headline: "Cut your next story.",
        kicker: "THE VIDEO EDITOR",
        drop_title: "Drop footage to start editing",
        drop_icon: home::Icon::Upload,
        formats: "MP4 / MOV / MKV / MXF / WAV / PNG",
        new_label: "New project",
        open_label: "Open project",
        new_shortcut: "",
        recent_title: "Recent projects",
        recent: &recent,
        tools: TOOLS,
        web,
    };
    let Some(action) = home::show(ui, &screen) else { return };
    let run = |app: &mut FilmcraftApp, id: &str, params: serde_json::Value| {
        if let Err(e) = crate::menus::invoke(app, &ctx, id, params) {
            app.ui.status = e;
        }
    };
    match action {
        home::Action::Url(url) => {
            crate::links::open(app, &ctx, &url);
            return;
        }
        // The menu command: it asks about unsaved changes first.
        home::Action::New => run(app, "file.newProject", json!({})),
        home::Action::Open => run(app, "file.open", json!({})),
        home::Action::Tool(0) => run(app, "file.import", json!({})),
        home::Action::Tool(1) => run(app, "file.newSequence", json!({})),
        home::Action::Tool(_) => run(app, "file.openDemoProject", json!({})),
        home::Action::OpenRecent(i) => {
            if let Some(path) = paths.get(i)
                && crate::panels::clip_dialogs::ask_before_open(app, path).is_none()
            {
                run(app, "file.open", json!({"path": path}));
            }
        }
        home::Action::Workspace => {}
    }
    app.ui.mode = Mode::Edit;
    leave();
}
