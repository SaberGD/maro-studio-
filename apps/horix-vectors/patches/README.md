# Horix patches

Diffs here apply in name order after `rebrand.py`'s edits (`hx.apply_patches`), against the
rebranded tree of VectorCraft 0.27.0.

- `80-horix-home`: the HORIX family's shared Home (`../../horix-common/home/horix_home.rs`, copied
  in by `rebrand.py` with `../home/horix_app_home.rs`). It replaces upstream's start screen and
  covers the window below the app bar, as Photoshop's Home does; Workspace (or Esc) leaves the
  empty workspace, and the Home button brings it back.
  The window is a Craft framework shell since 0.27: Home takes its body (`canvas.rs`), and while
  `menus::home_showing` the document tabs, Control bar, status bar and hints give no room
  (`app.rs`) and the dock hides every panel and the floating Tools (`panel_docking.rs`). Leaving
  Home with no document open is `dock_rt.home_left`, which `home_showing` reads. A command that
  shows a panel (F1 Help, Learn, the Window menu) leaves Home for it, or nothing would seem to happen.
- `85-horix-chords`: HORIX Colour Chords (`../../horix-common/home/horix_chords.rs`) as a section
  under the Color panel, beside upstream's own harmony rules in the Color Wheel (0.26+); a chord
  colour applies as a Color panel pick (and becomes the Color Guide's base, as upstream's picks do
  since 0.19). The docks redraw a panel only when its inputs change, so the chord chosen is one of
  the Color panel's inputs (`dock/inputs.rs`). The framework also runs a panel's body to measure it:
  those runs only take the section's room, or its widgets and open menu would be there twice. The
  section is egui's own widgets, which the framework leaves unstyled: `chords_visuals` gives them
  the interface theme's colours.
- `90-horix-languages`: HORIX is for Arabic and English only (Saber Group, 2026-11-11). The
  interface language pickers (Preferences and the app menu's Language) list English and العربية
  only, and a saved or system language outside those shows English (`i18n.rs`, `horix_offered`).
  Upstream's other translations stay in the code, hidden. Since 0.27 upstream ships an Arabic
  interface (`crates/ui-egui/src/i18n/ar.tsv`), so العربية is offered, and Auto picks it on an
  Arabic system or browser. `rebrand.py` (`arabic`) adds the Arabic of the labels HORIX changed.
