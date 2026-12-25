#!/usr/bin/env bash
set -euo pipefail
mkdir -p out
cp source/{NOTICE,LICENSE-MIT,LICENSE-APACHE,ATTRIBUTION.md} out/
cp source/assets/fonts/OFL-*.txt out/
printf "%s\n" "HORIX Motion preview by Saber Group. Based on EffectCraft 0.27.0. Modified UI, branding, settings location and update checks." >out/CHANGES.txt
if [[ "$RUNNER_OS" = Windows ]]; then
  cp source/target/release/effectcraft.exe out/HorixMotion.exe
else
  dir="HORIX Motion.app/Contents"
  mkdir -p "$dir"/{MacOS,Resources}
  cp source/target/release/effectcraft "$dir/MacOS/HorixMotion"
  cp apps/horix-motion/assets/app-icon/icon.icns "$dir/Resources/Motion.icns"
  cp apps/horix-motion/Info.plist "$dir/"
  plutil -lint "$dir/Info.plist"
  codesign --force --sign - "HORIX Motion.app"
  codesign --verify --strict "HORIX Motion.app"
  ditto -c -k --keepParent "HORIX Motion.app" out/HORIX-Motion.zip
fi
