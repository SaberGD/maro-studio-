# Horix patches

Diffs here apply in name order after `rebrand.py`'s edits (`hx.apply_patches`), against the
rebranded tree.

- `70-horix-theme`: the HORIX theme (`../theme/horix.json`, which `rebrand.py` fills in and copies to
  `crates/ui-egui/src/horix_theme.json`) as the default dark theme, listed first in Window >
  Appearance and added to the theme library, so Preferences > Interface lists it. The old Dark
  brightness level stands for it. The theme choice is kept in `HORIX/themes`, not in the folder
  ArtCraft's apps share. The copy in a person's library is imported once and wins over the compiled
  one, so later colour changes need `list_horix` to import again (compare the theme's `version`).
- `80-horix-home`: the HORIX family's shared Home (`../../horix-common/home/horix_home.rs`, copied
  in by `rebrand.py` with `../home/horix_app_home.rs`). It replaces the welcome/start screen and
  covers the window below the app bar, as Photoshop's Home does; Workspace (or Esc) leaves the
  empty workspace, and the Home button brings it back (it does not use upstream's own
  Home over a document, `home_over`).
- `85-horix-chords`: HORIX Colour Chords (`../../horix-common/home/horix_chords.rs`) under the
  Color panel (`panels/swatches.rs`, `framework::color_panel`), after upstream's spectrum or wheel and Add to Swatches: a chord colour
  applies as the ramp does (`object.color`), and Add to Swatches makes its colours swatches
  (`swatch.create`) in a colour group of their own (`swatch.newColorGroup`). A gradient fill shows
  upstream's gradient-stop editor without chords.

Made against DesignCraft 0.23.0 (`v0.23.0`). To refresh one after an upstream update: rebrand a
clean tree, commit it, apply the old diff with `git apply -3` (or cherry-pick), resolve, and write
`git diff` back here.
