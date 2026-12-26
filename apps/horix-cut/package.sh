#!/usr/bin/env bash
set -euo pipefail
mkdir -p out
cp source/{NOTICE,LICENSE-MIT,LICENSE-APACHE,ATTRIBUTION.md} out/
cp source/assets/fonts/OFL-*.txt out/
printf "%s\n" "HORIX Cut preview by Saber Group. Based on FilmCraft 0.21.1. Modified UI, branding, settings location and update checks." >out/CHANGES.txt
if [[ "$RUNNER_OS" = Windows ]]; then
  cp source/target/release/filmcraft.exe out/HorixCut.exe
else
  dir="HORIX Cut.app/Contents"
  mkdir -p "$dir"/{MacOS,Resources}
  cp source/target/release/filmcraft "$dir/MacOS/HorixCut"
  cp apps/horix-cut/assets/app-icon/icon.icns "$dir/Resources/Cut.icns"
  cp apps/horix-cut/Info.plist "$dir/"
  plutil -lint "$dir/Info.plist"
  codesign --force --sign - "HORIX Cut.app"
  codesign --verify --strict "HORIX Cut.app"
  ditto -c -k --keepParent "HORIX Cut.app" out/HORIX-Cut.zip
fi
