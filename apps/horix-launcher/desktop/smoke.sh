#!/usr/bin/env bash
# Try the launcher package.sh just built, on a CI machine (it installs and starts it).
#   windows: it starts, registers for notifications and starts with Windows
#   macos:   the same from Applications, and it can install every published app's disk image
set -euo pipefail

TARGET="${1:?usage: smoke.sh windows|macos}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
WORK="${HORIX_LAUNCHER_WORK:-$REPO/.horix-build/launcher-desktop}"
OUT="$REPO/deploy/horix-launcher-desktop"
VERSION="$(tr -d '[:space:]' < "$HERE/../VERSION")"
TRY="$(mktemp -d)"

wait_for() { for _ in $(seq 40); do "$@" >/dev/null 2>&1 && return 0; sleep 1; done; echo "error: never true: $*" >&2; return 1; }

case "$TARGET" in
  windows)
    export MSYS_NO_PATHCONV=1
    # Git Bash on the runners has no unzip.
    TRY="$(cygpath -m "$TRY")"
    python -m zipfile -e "$(cygpath -m "$OUT")/horix-launcher-$VERSION-windows-x64-portable.zip" "$TRY"
    "$TRY/horix-launcher.exe" &
    wait_for reg query 'HKCU\Software\Classes\AppUserModelId\ai.storyteller.horix-launcher' /v DisplayName
    wait_for reg query 'HKCU\Software\Microsoft\Windows\CurrentVersion\Run' /v 'HORIX Launcher'
    taskkill /F /IM horix-launcher.exe
    ;;
  macos)
    hdiutil attach -quiet -nobrowse -readonly -mountpoint "$TRY/dmg" "$OUT/horix-launcher-$VERSION-macos-universal.dmg"
    ditto "$TRY/dmg/HORIX Launcher.app" "/Applications/HORIX Launcher.app"
    hdiutil detach -quiet "$TRY/dmg"
    open "/Applications/HORIX Launcher.app"
    wait_for test -f "$HOME/Library/LaunchAgents/ai.storyteller.horix-launcher.plist"
    pgrep -f "/Applications/HORIX Launcher.app"
    pkill -f "/Applications/HORIX Launcher.app"

    python3 -I "$HERE/../feed/make_feed.py" "$TRY/feed.json"
    python3 -I - "$TRY/feed.json" > "$TRY/apps.txt" <<'PY'
import json, sys
for ident, app in json.load(open(sys.argv[1]))["release_info"]["apps"].items():
    release = app["latest_release"]
    if ident == "horix-launcher" or not release:
        continue
    # Universal, or Apple Silicon only (installing it runs nothing).
    dmg = next(a for a in release["assets"] if a["name"].startswith(ident + "-") and a["name"].endswith(".dmg"))
    print(ident, release["version"], dmg["download_url"])
PY
    mkdir "$TRY/apps"
    while read -r id version url; do
      curl -fsSL --retry 3 -o "$TRY/app.dmg" "$url"
      (cd "$WORK/src" && cargo run -q --release --locked -p artcraft-launcher-native --example mac_smoke -- "$id" "$version" "$TRY/app.dmg" "$TRY/apps") < /dev/null
      rm "$TRY/app.dmg"
    done < "$TRY/apps.txt"
    ls "$TRY/apps"
    ;;
esac
echo "smoke: ok"
