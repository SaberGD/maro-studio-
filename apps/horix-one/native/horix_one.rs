//! HORIX One: Horix Vectors (Vector), HORIX (Pixel), Horix Layout (Layout) and Horix Video (Video) in one
//! window, the way Affinity's personas are. The four apps run natively in this process on the window's
//! graphics device; the persona bar at the top shows one of them at a time, and its hand-off
//! buttons take the shown persona's work to another one:
//!
//! - Vector → Pixel as SVG (type as outlines, it opens as shape layers), Vector → Layout as PDF.
//! - Pixel → Vector as PNG, Pixel → Layout as PNG, Pixel → Video as PNG (imported into the project).
//! - Layout → Vector as PDF (the first page).
//!
//! What goes to Layout is placed on the spread in view (a new document when none is open).
//!
//! Each persona keeps its own documents, preferences, fonts and style: switching puts the shown
//! one's fonts and style back on the context ([`PhotocraftApp::horix_one_restyle`]). Only the shown
//! persona runs its frame, and only its interface runtime reads the window's keys and pointer
//! ([`Gates`]). Quitting asks about Video's unsaved project, then Layout's documents, then Vector's, then
//! Pixel's.
//!
//! Horix Video has no window frame of its own (its app uses the system's): while it shows in a borderless
//! window, the bar has the window's buttons and the window's edges resize it ([`One::edges`]).

use horix_layout_app as layout;
use horix_vectors_app as vectors;
use horix_video_app as video;
use photocraft_ui_egui::PhotocraftApp;

/// The bar's height in points.
const BAR: f32 = 34.0;
/// How near the window's top edge a drag of the bar resizes the window, in points.
const EDGE: f32 = 4.0;
/// How long a hand-off message stays up, in seconds.
const NOTE_SECONDS: f64 = 4.0;
/// The persona shown last, in eframe's storage.
const PERSONA_KEY: &str = "horix-one-persona";

const BACKGROUND: egui::Color32 = egui::Color32::from_rgb(14, 14, 15);
const TEXT: egui::Color32 = egui::Color32::from_rgb(232, 232, 234);
const ACCENT: egui::Color32 = egui::Color32::from_rgb(245, 166, 35);
const ON_ACCENT: egui::Color32 = egui::Color32::from_rgb(24, 18, 8);

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Persona {
    Vector,
    Pixel,
    Layout,
    Video,
}

impl Persona {
    fn key(self) -> &'static str {
        match self {
            Self::Vector => "vector",
            Self::Pixel => "pixel",
            Self::Layout => "layout",
            Self::Video => "video",
        }
    }

    fn from_key(key: &str) -> Option<Self> {
        match key {
            "vector" => Some(Self::Vector),
            "pixel" => Some(Self::Pixel),
            "layout" => Some(Self::Layout),
            "video" => Some(Self::Video),
            _ => None,
        }
    }

    /// Which interface runtime this persona has, in the order they are installed ([`Gates`]).
    fn runtime(self) -> usize {
        match self {
            Self::Pixel => 0,
            Self::Vector | Self::Layout => 1,
            Self::Video => 2,
        }
    }
}

/// Keeps the window's input from the interface runtimes of the personas that are not shown.
///
/// Pixel has its own Craft runtime on the window's context, Vector and Layout share another one, and Video has a
/// third (each at its own craft-libs revision). All are egui plugins that read every input, whichever persona shows:
/// a shortcut pressed in one persona was kept as a command for the other, and ran in it when it showed (Ctrl+N in
/// Vector opened New Document in Pixel). egui runs plugins in the order they were added, so a gate before, between
/// and after them takes the events away from a hidden one and puts them back after it.
pub struct Gates(std::sync::Arc<std::sync::Mutex<GateState>>);

#[derive(Default)]
struct GateState {
    /// The runtime of the persona that shows ([`Persona::runtime`]).
    shown: usize,
    /// What the hidden runtime after the last gate does not see.
    held: Option<Held>,
}

struct Held {
    events: Vec<egui::Event>,
    hovered: Vec<egui::HoveredFile>,
    dropped: Vec<egui::DroppedFileHandle>,
}

impl Gates {
    /// Before Pixel installs its runtime.
    pub fn new(ctx: &egui::Context) -> Self {
        let gates = Self(Default::default());
        ctx.add_plugin(Gate::<0>(gates.0.clone()));
        gates
    }
}

/// The runtimes on the window's context: Pixel's, Vector's and Layout's, Video's.
const RUNTIMES: usize = 3;

/// The gate before runtime `AT`, which is after runtime `AT - 1`; the last one ([`RUNTIMES`]) is after them all.
struct Gate<const AT: usize>(std::sync::Arc<std::sync::Mutex<GateState>>);

impl GateState {
    fn hold(&mut self, input: &mut egui::RawInput) {
        // The window's own facts stay: a runtime follows its focus and the system's theme while hidden.
        let kept = input.events.iter().filter(|e| matches!(e, egui::Event::WindowFocused(_) | egui::Event::SystemTheme(_))).cloned().collect();
        self.held = Some(Held {
            events: std::mem::replace(&mut input.events, kept),
            hovered: std::mem::take(&mut input.hovered_files),
            dropped: std::mem::take(&mut input.dropped_files),
        });
    }

    fn release(&mut self, input: &mut egui::RawInput) {
        // What the hidden runtime added to the input is for its own interface, which does not run.
        if let Some(held) = self.held.take() {
            input.events = held.events;
            input.hovered_files = held.hovered;
            input.dropped_files = held.dropped;
        }
    }
}

impl<const AT: usize> egui::Plugin for Gate<AT> {
    fn debug_name(&self) -> &'static str {
        "horix_one.gate"
    }

    fn input_hook(&mut self, _ctx: &egui::Context, input: &mut egui::RawInput) {
        let mut state = self.0.lock().unwrap_or_else(std::sync::PoisonError::into_inner);
        // What the runtime before this gate did not see is back for the next one, or for the shown persona.
        state.release(input);
        if AT < RUNTIMES && AT != state.shown {
            state.hold(input);
        }
    }
}

pub struct One {
    gates: Gates,
    pixel: Box<PhotocraftApp>,
    vector: vectors::App,
    layout: layout::Persona,
    video: video::Persona,
    persona: Persona,
    /// The persona in use when the window was asked to close: closing shows the ones with unsaved work, then Pixel,
    /// and the next start opens the one in use.
    closing_from: Option<Persona>,
    /// Whether HORIX draws the window's frame, so that the bar holds its top edge.
    draws_frame: bool,
    /// A message from the last hand-off and when it went up (the context's time).
    note: Option<(String, f64)>,
}

impl One {
    pub fn new(cc: &eframe::CreationContext<'_>, pixel: Box<PhotocraftApp>, custom_titlebar: bool, opened_files: bool, gates: Gates) -> Result<Self, Box<dyn std::error::Error + Send + Sync>> {
        cc.egui_ctx.add_plugin(Gate::<1>(gates.0.clone()));
        let vector = vectors::horix_one_persona(cc, custom_titlebar);
        let layout = layout::horix_one_persona(cc, custom_titlebar);
        cc.egui_ctx.add_plugin(Gate::<2>(gates.0.clone()));
        let video = video::horix_one_persona(cc)?;
        cc.egui_ctx.add_plugin(Gate::<3>(gates.0.clone()));
        // Files from the command line or the OS open in Pixel; otherwise the persona shown last.
        let saved = cc.storage.and_then(|s| s.get_string(PERSONA_KEY)).and_then(|k| Persona::from_key(&k));
        let persona = if opened_files { Persona::Pixel } else { saved.unwrap_or(Persona::Pixel) };
        // Pixel's start-up styled nothing yet; Vector and Layout style themselves on their first frame.
        let mut one = Self { gates, pixel, vector, layout, video, persona: Persona::Pixel, closing_from: None, draws_frame: custom_titlebar, note: None };
        one.switch(persona);
        Ok(one)
    }

    /// Show `to`, with its own fonts and style from the next frame.
    pub fn switch(&mut self, to: Persona) {
        self.closing_from = None;
        if to == self.persona {
            return;
        }
        if self.persona == Persona::Video {
            self.video.hide();
        }
        self.persona = to;
        self.gates.0.lock().unwrap_or_else(std::sync::PoisonError::into_inner).shown = to.runtime();
        match to {
            Persona::Pixel => self.pixel.horix_one_restyle(),
            Persona::Vector => self.vector.app().horix_one_restyle(),
            Persona::Layout => self.layout.app().horix_one_restyle(),
            Persona::Video => self.video.show(),
        }
    }

    fn say(&mut self, ctx: &egui::Context, message: impl Into<String>) {
        self.note = Some((message.into(), ctx.input(|i| i.time)));
        ctx.request_repaint();
    }

    /// The persona each hand-off button of the shown persona goes to.
    fn targets(&self) -> &'static [Persona] {
        match self.persona {
            Persona::Vector => &[Persona::Pixel, Persona::Layout],
            Persona::Pixel => &[Persona::Vector, Persona::Layout, Persona::Video],
            Persona::Layout => &[Persona::Vector],
            Persona::Video => &[],
        }
    }

    /// A hand-off button: the shown persona's document goes to `to`.
    pub fn hand_off(&mut self, ctx: &egui::Context, to: Persona) {
        let result = match (self.persona, to) {
            (Persona::Vector, Persona::Pixel) => self.vector_to_pixel(),
            (Persona::Pixel, Persona::Vector) => self.pixel_to_vector(),
            (Persona::Vector, Persona::Layout) => self.vector_to_layout(),
            (Persona::Pixel, Persona::Layout) => self.pixel_to_layout(),
            (Persona::Pixel, Persona::Video) => self.pixel_to_video(),
            (Persona::Layout, Persona::Vector) => self.layout_to_vector(),
            _ => return,
        };
        match result {
            Ok(message) => self.say(ctx, message),
            Err(message) => self.say(ctx, message),
        }
    }

    fn vector_to_pixel(&mut self) -> Result<String, String> {
        let stem = self.vector_stem();
        let svg = match self.vector.export_svg() {
            Ok(Some(svg)) => svg,
            Ok(None) => return Err("Nothing to open: open or make a drawing in Vector first.".into()),
            Err(e) => return Err(format!("The drawing couldn't be exported: {e}")),
        };
        self.pixel.open_bytes(&format!("{stem}.svg"), &svg).map_err(|e| format!("Pixel couldn't open the drawing: {e}"))?;
        self.switch(Persona::Pixel);
        Ok("The drawing opened in Pixel as shape layers.".into())
    }

    /// Pixel's active image as PNG, and its name without the extension.
    fn pixel_png(&mut self) -> Result<(String, Vec<u8>), String> {
        let Some(name) = self.pixel.session.active().map(|d| d.doc.name.clone()) else {
            return Err("Nothing to send: open or make an image in Pixel first.".into());
        };
        let stem = file_stem(&name);
        let path = std::env::temp_dir().join(format!("horix-one-{}-{stem}.png", std::process::id()));
        let exported = self.pixel.run("file.export.quickExport", serde_json::json!({"path": path.to_string_lossy()}));
        let bytes = exported.and_then(|_| std::fs::read(&path).map_err(|e| e.to_string()));
        let _ = std::fs::remove_file(&path);
        let bytes = bytes.map_err(|e| format!("The image couldn't be exported: {e}"))?;
        Ok((stem, bytes))
    }

    fn pixel_to_vector(&mut self) -> Result<String, String> {
        let (stem, bytes) = self.pixel_png()?;
        self.vector.open_bytes(&format!("{stem}.png"), &bytes).map_err(|e| format!("Vector couldn't open the image: {e}"))?;
        self.switch(Persona::Vector);
        Ok("The image opened in Vector.".into())
    }

    fn pixel_to_layout(&mut self) -> Result<String, String> {
        let (stem, bytes) = self.pixel_png()?;
        self.layout.place_bytes(&format!("{stem}.png"), &bytes).map_err(|e| format!("Layout couldn't place the image: {e}"))?;
        self.switch(Persona::Layout);
        Ok("The image is placed in Layout.".into())
    }

    fn pixel_to_video(&mut self) -> Result<String, String> {
        let (stem, bytes) = self.pixel_png()?;
        let folder = self.video.import_folder().ok_or("Video has no folder to keep the image in: save the project first.")?;
        // A picture sent before may be in use in the project: the new one goes beside it.
        let name = (1..)
            .map(|n| if n == 1 { format!("{stem}.png") } else { format!("{stem} {n}.png") })
            .find(|name| !folder.join(name).exists())
            .unwrap_or_else(|| format!("{stem}.png"));
        self.video.import_bytes(&folder, &name, &bytes).map_err(|e| format!("Video couldn't import the image: {e}"))?;
        self.switch(Persona::Video);
        Ok("The image is in Video's project.".into())
    }

    fn vector_to_layout(&mut self) -> Result<String, String> {
        let stem = self.vector_stem();
        let pdf = match self.vector.export_pdf() {
            Ok(Some(pdf)) => pdf,
            Ok(None) => return Err("Nothing to send: open or make a drawing in Vector first.".into()),
            Err(e) => return Err(format!("The drawing couldn't be exported: {e}")),
        };
        self.layout.place_bytes(&format!("{stem}.pdf"), &pdf).map_err(|e| format!("Layout couldn't place the drawing: {e}"))?;
        self.switch(Persona::Layout);
        Ok("The drawing is placed in Layout.".into())
    }

    fn layout_to_vector(&mut self) -> Result<String, String> {
        let session = &self.layout.app().session;
        let active = session.active_index().and_then(|i| session.documents().get(i));
        let stem = active.map(|d| file_stem(&d.title())).unwrap_or_else(|| "from-layout".into());
        let pdf = match self.layout.export_pdf() {
            Ok(Some(pdf)) => pdf,
            Ok(None) => return Err("Nothing to send: open or make a document in Layout first.".into()),
            Err(e) => return Err(format!("The page couldn't be exported: {e}")),
        };
        self.vector.open_bytes(&format!("{stem}.pdf"), &pdf).map_err(|e| format!("Vector couldn't open the page: {e}"))?;
        self.switch(Persona::Vector);
        Ok("The first page opened in Vector.".into())
    }

    /// The name of Vector's active drawing without its folder and extension.
    fn vector_stem(&mut self) -> String {
        self.vector.app().session.active().and_then(|d| d.path.as_deref().map(file_stem)).unwrap_or_else(|| "from-vector".into())
    }

    fn bar(&mut self, ui: &mut egui::Ui) {
        let mac = cfg!(target_os = "macos");
        egui::Panel::top("horix-one-personas")
            .exact_size(BAR)
            .frame(egui::Frame::NONE.fill(BACKGROUND).inner_margin(egui::Margin { left: if mac { 78 } else { 10 }, right: 10, top: 0, bottom: 0 }))
            .show(ui, |ui| {
                // The bar's free space moves the window, and a double click maximizes it.
                let whole = ui.max_rect();
                let drag = ui.interact(whole, ui.scope_id().with("drag"), egui::Sense::click_and_drag());
                let edge = self.top_edge(ui.ctx());
                if edge.is_some() && drag.hovered() {
                    ui.ctx().set_cursor_icon(egui::CursorIcon::ResizeVertical);
                }
                if drag.drag_started_by(egui::PointerButton::Primary) {
                    ui.ctx().send_viewport_cmd(edge.map_or(egui::ViewportCommand::StartDrag, egui::ViewportCommand::BeginResize));
                }
                if drag.double_clicked() {
                    let max = ui.ctx().input(|i| i.viewport().maximized.unwrap_or(false));
                    ui.ctx().send_viewport_cmd(egui::ViewportCommand::Maximized(!max));
                }
                ui.horizontal_centered(|ui| {
                    ui.spacing_mut().item_spacing.x = 6.0;
                    ui.label(egui::RichText::new("HORIX").strong().size(14.0).color(TEXT));
                    ui.label(egui::RichText::new("ONE").strong().size(14.0).color(ACCENT));
                    ui.add_space(14.0);
                    for (persona, label) in [(Persona::Vector, "Vector"), (Persona::Pixel, "Pixel"), (Persona::Layout, "Layout"), (Persona::Video, "Video")] {
                        if persona_button(ui, label, self.persona == persona).clicked() {
                            self.switch(persona);
                        }
                    }
                    ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                        if self.frame_is_the_bars() {
                            window_buttons(ui);
                        }
                        // Right to left: the last target first.
                        for &to in self.targets().iter().rev() {
                            let (label, tip) = match (self.persona, to) {
                                (Persona::Vector, Persona::Pixel) => ("Open in Pixel  →", "Open this drawing in Pixel as shape layers (type as outlines)"),
                                (Persona::Pixel, Persona::Vector) => ("Open in Vector  →", "Open this image in Vector"),
                                (Persona::Layout, Persona::Vector) => ("Open in Vector  →", "Open this document's first page in Vector"),
                                (Persona::Pixel, Persona::Video) => ("Send to Video  →", "Import this image into Video's project"),
                                (Persona::Vector, _) => ("Place in Layout  →", "Place this drawing on the spread in Layout"),
                                _ => ("Place in Layout  →", "Place this image on the spread in Layout"),
                            };
                            let button = egui::Button::new(egui::RichText::new(label).size(13.0).color(TEXT))
                                .fill(egui::Color32::from_rgb(34, 34, 38))
                                .stroke(egui::Stroke::new(1.0, egui::Color32::from_rgb(60, 60, 66)))
                                .corner_radius(6.0);
                            if ui.add(button).on_hover_text(tip).clicked() {
                                self.hand_off(ui.ctx(), to);
                            }
                        }
                    });
                });
            });
    }

    /// The window's top edge when the pointer's press (or the pointer) is on it: the bar covers the edge the
    /// persona's own title bar holds in its own app. AppKit resizes its windows itself.
    fn top_edge(&self, ctx: &egui::Context) -> Option<egui::ResizeDirection> {
        if !self.draws_frame || cfg!(target_os = "macos") {
            return None;
        }
        ctx.input(|i| {
            let fixed = i.viewport().maximized.unwrap_or(false) || i.viewport().fullscreen.unwrap_or(false);
            let at = i.pointer.press_origin().or(i.pointer.hover_pos())?;
            (!fixed && at.y < i.viewport_rect().top() + EDGE).then_some(egui::ResizeDirection::North)
        })
    }

    /// Whether the bar has the window's buttons and this struct its resizing: a borderless window (not on macOS,
    /// where AppKit has them) while Video, which draws none, shows.
    fn frame_is_the_bars(&self) -> bool {
        self.draws_frame && !cfg!(target_os = "macos") && self.persona == Persona::Video
    }

    /// The window's other edges and corners resize it while Video shows ([`One::top_edge`] is the bar's).
    fn edges(&self, ctx: &egui::Context) {
        if !self.frame_is_the_bars() {
            return;
        }
        let Some((window, at)) = ctx.input(|i| {
            let fixed = i.viewport().maximized.unwrap_or(false) || i.viewport().fullscreen.unwrap_or(false);
            i.pointer.latest_pos().filter(|_| !fixed).map(|at| (i.viewport_rect(), at))
        }) else {
            return;
        };
        let Some(edge) = edge_at(window, at) else { return };
        let size = egui::vec2(EDGE * 2.0, EDGE * 2.0);
        egui::Area::new(egui::Id::unique("horix-one-edge")).order(egui::Order::Tooltip).constrain(false).fixed_pos(at - size / 2.0).show(ctx, |ui| {
            let (_, grip) = ui.allocate_exact_size(size, egui::Sense::drag());
            if grip.hovered() || grip.dragged() {
                ctx.set_cursor_icon(match edge {
                    egui::ResizeDirection::West | egui::ResizeDirection::East => egui::CursorIcon::ResizeHorizontal,
                    egui::ResizeDirection::SouthWest | egui::ResizeDirection::NorthEast => egui::CursorIcon::ResizeNeSw,
                    egui::ResizeDirection::SouthEast | egui::ResizeDirection::NorthWest => egui::CursorIcon::ResizeNwSe,
                    _ => egui::CursorIcon::ResizeVertical,
                });
            }
            if grip.drag_started_by(egui::PointerButton::Primary) {
                ctx.send_viewport_cmd(egui::ViewportCommand::BeginResize(edge));
            }
        });
    }

    fn note(&mut self, ctx: &egui::Context) {
        let Some((message, at)) = &self.note else { return };
        let left = NOTE_SECONDS - (ctx.input(|i| i.time) - at);
        if left <= 0.0 {
            self.note = None;
            return;
        }
        ctx.request_repaint_after(std::time::Duration::from_secs_f64(left.min(0.5)));
        let message = message.clone();
        egui::Area::new(egui::Id::unique("horix-one-note"))
            .order(egui::Order::Tooltip)
            .anchor(egui::Align2::CENTER_BOTTOM, egui::vec2(0.0, -48.0))
            .interactable(false)
            .show(ctx, |ui| {
                egui::Frame::NONE.fill(BACKGROUND).stroke(egui::Stroke::new(1.0, ACCENT)).corner_radius(8.0).inner_margin(egui::Margin::symmetric(14, 9)).show(
                    ui,
                    |ui| {
                        ui.label(egui::RichText::new(message).size(13.0).color(TEXT));
                    },
                );
            });
    }
}

fn persona_button(ui: &mut egui::Ui, label: &str, active: bool) -> egui::Response {
    let text = egui::RichText::new(label).size(13.0).color(if active { ON_ACCENT } else { TEXT });
    let button = egui::Button::new(text).corner_radius(6.0).min_size(egui::vec2(64.0, 24.0));
    let button = if active { button.fill(ACCENT) } else { button.fill(egui::Color32::TRANSPARENT) };
    ui.add(button)
}

/// Minimize, maximize or restore, and close, from the right (the layout is right to left).
fn window_buttons(ui: &mut egui::Ui) {
    let maximized = ui.ctx().input(|i| i.viewport().maximized.unwrap_or(false));
    ui.scope(|ui| {
        ui.spacing_mut().item_spacing.x = 0.0;
        for (name, command) in [
            ("Close", egui::ViewportCommand::Close),
            (if maximized { "Restore" } else { "Maximize" }, egui::ViewportCommand::Maximized(!maximized)),
            ("Minimize", egui::ViewportCommand::Minimized(true)),
        ] {
            let (rect, button) = ui.allocate_exact_size(egui::vec2(42.0, BAR), egui::Sense::click());
            button.widget_info(|| egui::WidgetInfo::labeled(egui::WidgetType::Button, true, name));
            let close = name == "Close";
            if button.hovered() {
                let fill = if close { egui::Color32::from_rgb(196, 43, 28) } else { egui::Color32::from_rgb(44, 44, 48) };
                ui.painter().rect_filled(rect, 0.0, fill);
            }
            let (stroke, c) = (egui::Stroke::new(1.0, TEXT), rect.center());
            match name {
                "Close" => {
                    ui.painter().line_segment([c + egui::vec2(-5.0, -5.0), c + egui::vec2(5.0, 5.0)], stroke);
                    ui.painter().line_segment([c + egui::vec2(-5.0, 5.0), c + egui::vec2(5.0, -5.0)], stroke);
                }
                "Minimize" => {
                    ui.painter().line_segment([c + egui::vec2(-5.0, 0.0), c + egui::vec2(5.0, 0.0)], stroke);
                }
                _ => {
                    let side = if maximized { 8.0 } else { 10.0 };
                    ui.painter().rect_stroke(egui::Rect::from_center_size(c, egui::vec2(side, side)), 0.0, stroke, egui::StrokeKind::Middle);
                }
            }
            if button.on_hover_text(name).clicked() {
                ui.ctx().send_viewport_cmd(command);
            }
        }
        ui.add_space(8.0);
    });
}

/// The edge or corner of `window` that `at` is on, except the top edge between its corners (the bar's).
fn edge_at(window: egui::Rect, at: egui::Pos2) -> Option<egui::ResizeDirection> {
    use egui::ResizeDirection as D;
    let (left, right) = (at.x < window.left() + EDGE, at.x > window.right() - EDGE);
    let (top, bottom) = (at.y < window.top() + EDGE, at.y > window.bottom() - EDGE);
    match (left, right, top, bottom) {
        (true, _, true, _) => Some(D::NorthWest),
        (_, true, true, _) => Some(D::NorthEast),
        (true, _, _, true) => Some(D::SouthWest),
        (_, true, _, true) => Some(D::SouthEast),
        (true, ..) => Some(D::West),
        (_, true, ..) => Some(D::East),
        (_, _, _, true) => Some(D::South),
        _ => None,
    }
}

/// A file name without its folder and extension.
fn file_stem(name: &str) -> String {
    let base = name.rsplit(['/', '\\']).next().unwrap_or(name);
    let stem = base.rsplit_once('.').map_or(base, |(stem, _)| stem);
    if stem.is_empty() { "untitled".into() } else { stem.into() }
}

impl eframe::App for One {
    fn logic(&mut self, ctx: &egui::Context, frame: &mut eframe::Frame) {
        // Quitting: Video, Layout, then Vector, ask about their unsaved documents; once they have none, Pixel asks
        // about its own and leaves (on macOS through AppKit).
        if ctx.input(|i| i.viewport().close_requested()) {
            let first = if self.video.unsaved() {
                Persona::Video
            } else if self.layout.unsaved() {
                Persona::Layout
            } else if self.vector.app().horix_one_unsaved() {
                Persona::Vector
            } else {
                Persona::Pixel
            };
            let from = self.closing_from.unwrap_or(self.persona);
            self.switch(first);
            self.closing_from = Some(from);
        }
        match self.persona {
            Persona::Pixel => self.pixel.logic(ctx, frame),
            Persona::Vector => self.vector.logic(ctx, frame),
            Persona::Layout => self.layout.logic(ctx, frame),
            Persona::Video => self.video.logic(ctx, frame),
        }
    }

    fn raw_input_hook(&mut self, ctx: &egui::Context, raw_input: &mut egui::RawInput) {
        // The bar is the window's own: the personas place their menus, dialogs and full-window views in
        // `content_rect`, which starts below it. Their other windows have no bar.
        if raw_input.viewport_id == egui::ViewportId::ROOT {
            raw_input.safe_area_insets = Some(egui::SafeAreaInsets(egui::epaint::MarginF32 { top: BAR, ..Default::default() }));
        }
        match self.persona {
            Persona::Pixel => self.pixel.raw_input_hook(ctx, raw_input),
            Persona::Vector | Persona::Layout | Persona::Video => {
                // The window stays borderless whichever persona shows (Pixel made it, #2246).
                if let Some(window_frame) = self.pixel.services.window_frame.as_mut() {
                    window_frame();
                }
                match self.persona {
                    Persona::Vector => self.vector.raw_input_hook(ctx, raw_input),
                    Persona::Layout => self.layout.raw_input_hook(ctx, raw_input),
                    _ => self.video.raw_input_hook(ctx, raw_input),
                }
            }
        }
    }

    fn ui(&mut self, ui: &mut egui::Ui, frame: &mut eframe::Frame) {
        self.bar(ui);
        // A persona fills the `max_rect` it is given, which for the window's own `Ui` includes the bar.
        let room = ui.available_rect_before_wrap();
        ui.scope_builder(egui::UiBuilder::new().id_salt(self.persona.key()).max_rect(room), |ui| match self.persona {
            Persona::Pixel => self.pixel.ui(ui, frame),
            Persona::Vector => self.vector.ui(ui, frame),
            Persona::Layout => self.layout.ui(ui, frame),
            Persona::Video => self.video.ui(ui, frame),
        });
        self.edges(ui.ctx());
        self.note(ui.ctx());
    }

    fn save(&mut self, storage: &mut dyn eframe::Storage) {
        storage.set_string(PERSONA_KEY, self.closing_from.unwrap_or(self.persona).key().into());
    }

    #[cfg(not(target_os = "macos"))]
    fn on_exit(&mut self) {
        self.video.on_exit();
        self.layout.on_exit();
        self.vector.on_exit();
        self.pixel.on_exit();
    }
    // Horix Vectors' macOS build turns on eframe's OpenGL renderer, which adds its context here.
    #[cfg(target_os = "macos")]
    fn on_exit(&mut self, gl: Option<&eframe::glow::Context>) {
        self.video.on_exit(gl);
        self.layout.on_exit(gl);
        self.vector.on_exit(gl);
        self.pixel.on_exit(gl);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn file_stems() {
        assert_eq!(file_stem("/a/b/logo.vectorcraft"), "logo");
        assert_eq!(file_stem("C:\\work\\photo.final.psd"), "photo.final");
        assert_eq!(file_stem("Untitled-1"), "Untitled-1");
        assert_eq!(file_stem(".svg"), "untitled");
    }

    #[test]
    fn only_the_shown_personas_runtime_reads_the_keys() {
        /// Stands for a runtime: counts the text it reads.
        struct Runtime<const N: u8>(std::sync::Arc<std::sync::Mutex<usize>>);
        impl<const N: u8> egui::Plugin for Runtime<N> {
            fn debug_name(&self) -> &'static str {
                "runtime"
            }
            fn input_hook(&mut self, _: &egui::Context, input: &mut egui::RawInput) {
                *self.0.lock().unwrap() += input.events.iter().filter(|e| matches!(e, egui::Event::Text(_))).count();
            }
        }
        let ctx = egui::Context::default();
        let counts: [std::sync::Arc<std::sync::Mutex<usize>>; RUNTIMES] = Default::default();
        let gates = Gates::new(&ctx);
        ctx.add_plugin(Runtime::<0>(counts[0].clone()));
        ctx.add_plugin(Gate::<1>(gates.0.clone()));
        ctx.add_plugin(Runtime::<1>(counts[1].clone()));
        ctx.add_plugin(Gate::<2>(gates.0.clone()));
        ctx.add_plugin(Runtime::<2>(counts[2].clone()));
        ctx.add_plugin(Gate::<3>(gates.0.clone()));
        for (persona, expected) in [(Persona::Pixel, [1, 0, 0]), (Persona::Layout, [1, 1, 0]), (Persona::Video, [1, 1, 1])] {
            gates.0.lock().unwrap().shown = persona.runtime();
            let mut reached = 0;
            let input = egui::RawInput { events: vec![egui::Event::Text("b".into())], ..Default::default() };
            ctx.run_ui(input, |ui| reached = ui.input(|i| i.events.len())).drop_without_applying_deltas();
            assert_eq!(counts.each_ref().map(|n| *n.lock().unwrap()), expected);
            assert_eq!(reached, 1, "the shown persona's interface reads the key");
        }
    }

    #[test]
    fn persona_keys_round_trip() {
        for p in [Persona::Vector, Persona::Pixel, Persona::Layout, Persona::Video] {
            assert_eq!(Persona::from_key(p.key()), Some(p));
        }
        assert_eq!(Persona::from_key("audio"), None);
    }

    #[test]
    fn the_windows_edges_and_corners() {
        use egui::ResizeDirection as D;
        let window = egui::Rect::from_min_size(egui::Pos2::ZERO, egui::vec2(800.0, 600.0));
        for (x, y, edge) in [
            (1.0, 300.0, Some(D::West)),
            (799.0, 300.0, Some(D::East)),
            (400.0, 599.0, Some(D::South)),
            (1.0, 599.0, Some(D::SouthWest)),
            (799.0, 1.0, Some(D::NorthEast)),
            // The bar's own.
            (400.0, 1.0, None),
            (400.0, 300.0, None),
        ] {
            assert_eq!(edge_at(window, egui::pos2(x, y)), edge, "at {x}, {y}");
        }
    }
}
