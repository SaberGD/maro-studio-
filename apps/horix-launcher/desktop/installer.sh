#!/usr/bin/env bash
# Wrap the launcher's Windows portable zip (package.sh windows) in an installer.
#
# Usage: apps/horix-launcher/desktop/installer.sh <horix-launcher-<v>-windows-x64-portable.zip> [out-dir]
#   -> <out-dir>/horix-launcher-<v>-windows-x64-setup.exe (out-dir: the zip's folder)
# Needs: makensis (NSIS 3; `apt-get install nsis`), unzip. Runs on Linux.
set -euo pipefail

ZIP="$(realpath "${1:?usage: installer.sh <portable.zip> [out-dir]}")"
OUT="$(realpath "${2:-$(dirname "$ZIP")}")"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VERSION="$(tr -d '[:space:]' < "$HERE/../VERSION")"
[ "$(basename "$ZIP")" = "horix-launcher-$VERSION-windows-x64-portable.zip" ] \
  || { echo "error: $ZIP is not version $VERSION's portable zip" >&2; exit 1; }

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
unzip -q "$ZIP" -d "$WORK/files"
# The uninstaller removes these files by name: a new one must be added there too.
[ "$(cd "$WORK/files" && find . -mindepth 1 | LC_ALL=C sort | tr '\n' ' ')" = "./LICENSE-APACHE ./LICENSE-MIT ./NOTICE ./horix-launcher.exe ./portable.txt " ] \
  || { echo "error: the zip's files changed; update installer.nsi's Uninstall section" >&2; exit 1; }
EXE="$OUT/horix-launcher-$VERSION-windows-x64-setup.exe"
makensis -V2 -INPUTCHARSET UTF8 "-DVERSION=$VERSION" "-DFILES=$WORK/files" "-DOUT=$EXE" \
  "-DICON=$HERE/../assets/app-icon/icon.ico" "$HERE/installer.nsi"
ls -l "$EXE"
