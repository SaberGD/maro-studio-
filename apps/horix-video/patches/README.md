# Horix patches

Diffs here apply in name order after `rebrand.py`'s edits (`hx.apply_patches`), against the
rebranded tree.

- `80-horix-home`: the HORIX family's shared Home (`../../horix-common/home/horix_home.rs`, copied
  in by `rebrand.py` with `../home/horix_app_home.rs`). It shows at start over an empty project,
  hides itself once the project changes (an import, an opened project, a new sequence), and the
  header's Home button brings it back.

Made against FilmCraft 0.21.1 (`v0.21.1`). To refresh one after an upstream update: rebrand a
clean tree, commit it, apply the old diff with `git apply -3` (or cherry-pick), resolve, and write
`git diff` back here.
