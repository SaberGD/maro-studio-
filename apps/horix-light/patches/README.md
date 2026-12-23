# Horix Light patches

Diffs here apply in name order after `rebrand.py`'s edits (`hx.apply_patches`), against the
rebranded tree. Made against LightCraft 0.23.0 (`v0.23.0`).

- `50-horix-ai`: HORIX AI masks in the browser (MobileSAM Object, IS-Net Subject/Background; the
  page runs the models with onnxruntime-web, `window.horixLight` in `index.html`; the engine queues
  requests in `Segmenter::external`, `crates/engine/src/segment/external.rs`, and the page answers with
  `mask.horixResult`). Desktop keeps upstream's SAM 3.
  0.23 hides Object and Describe in builds without SAM 3 (`Segmenter::AVAILABLE`): the patch shows Object
  also when `Segmenter::external` is set (`panels/masking.rs`); Describe stays hidden on the web.
- `80-horix-home`: the HORIX family's shared Home (`../../horix-common/home/horix_home.rs`, copied in by
  `rebrand.py` with `../home/horix_app_home.rs`). It covers the window below the top bar
  (`app/shell.rs`: Home takes the framework shell's body, and the tool strip is left out), as
  Photoshop's Home does; the Home button (`panels/topbar.rs`) brings it back.
  Home also lists the recent libraries and opens one. Upstream's start-up library chooser
  (`Launch::Ask`) and its library error window are modal and still drawn over Home (`app/frame.rs`).
- `85-horix-chords`: Colour Chords under Color Grading (`panels/edit/grading.rs`), from the
  highlights' (else midtones', shadows') hue, set on the wheels in one step.
- `90-horix-languages`: Arabic and English only. The Settings row and the browser's
  language detection offer English (and Arabic, if a catalogue ever ships); the other translations stay
  in the code, hidden (their commands and saved settings still work, for the control channel and old
  settings files). LightCraft 0.22 moved the picker into Settings (a dropdown since 0.23).

To refresh one after an upstream update: rebrand a clean tree, commit it, cherry-pick (or
`git apply -3`) the old diff, resolve, and write `git diff` back here.
