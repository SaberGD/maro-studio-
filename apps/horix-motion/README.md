# HORIX Motion — Saber Group

Desktop preview based on [EffectCraft 0.27.0](https://github.com/storytold/effectcraft/tree/f34b176a0ced3c852ecc5be9addffcfdbbdc1573). The editor and renderer come from upstream. This variant uses the HORIX falcon with a play badge, HORIX dark palette, Saber Group links, separate preferences and no automatic checks against upstream releases. The project extension remains .ecproj.

## Build
The HORIX Motion preview workflow builds Windows x64 and Apple Silicon macOS. Download the matching artifact and extract it. On macOS extract the inner zip too. These are internal tests without a publisher signature or notarization. There is no automatic deployment or Launcher release.

For a local build install Rust stable (at least 1.95), Python 3.10+ and native build tools for your platform. From the repository root use a fresh source directory each time.

```sh
git clone --depth 1 --branch v0.27.0 https://github.com/storytold/effectcraft source
test "$(git -C source rev-parse HEAD)" = f34b176a0ced3c852ecc5be9addffcfdbbdc1573
python3 -X utf8 -I apps/horix-motion/rebrand.py source
(cd source && cargo build --release --locked -p effectcraft)
```

To regenerate artwork with CairoSVG and Pillow installed run
`python3 apps/horix-common/tools/make_icons.py motion apps/horix-motion/assets/app-icon`.

## Desktop acceptance check
1. Check the window title, falcon and Help → About credits.
2. Create a 1920×1080 composition, add text and keyframe its position at 0 and 2 seconds.
3. Scrub the timeline, preview playback and undo the second keyframe.
4. Redo, save a new .ecproj, reopen it and compare the first and last frames.
5. Render a short image sequence and verify the frame count and dimensions.

Keep original projects backed up. Upstream is alpha and full AEP compatibility is not guaranteed. Retain the attribution, licence and font notices in the distribution.

## Published preview
- Browser editor at https://motion.horix.live/ (run HORIX Motion web on the default branch to rebuild and deploy).
- [Desktop 0.27.0](https://github.com/SaberGD/maro-studio-/releases/tag/horix-motion-v0.27.0) uses the engine version for Launcher compatibility. The published Windows archive contains horix-motion.exe and portable.txt. The Mac DMG is Apple Silicon only.
- Launcher 1.0.8 adds the Motion catalog item. Keep the catalog, feed prefix and direct landing-page links in sync on new versions. Run Publish HORIX download pages only after both builds and the Launcher web catalog are live.
