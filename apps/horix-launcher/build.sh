#!/usr/bin/env bash
# Package the static HORIX Launcher catalog for horix.si/launcher/.
# The Windows launcher is built separately from craft-launcher 0.4.1.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
WORK="${HORIX_LAUNCHER_WORK:-$REPO/.horix-build/launcher}"
OUT="$REPO/deploy/horix-launcher"
VERSION="$(tr -d '[:space:]' < "$HERE/VERSION")"
SITE="$WORK/site/horix-launcher"

rm -rf "$WORK/site"
mkdir -p "$SITE/fonts" "$SITE/icons" "$OUT"
cp "$HERE/web/"{index.html,styles.css,launcher.js} "$SITE/"
cp "$HERE/assets/app-icon/favicon.svg" "$SITE/favicon.svg"
cp "$REPO/apps/sg-ps/assets/horix-symbol.svg" "$SITE/horix.svg"
cp "$HERE/assets/app-icons/"*.png "$SITE/icons/"
cp "$REPO/apps/sg-ps/assets/fonts/"{cairo-arabic-{400,700}-normal.woff2,OFL-Cairo.txt} "$SITE/fonts/"
BUILD_ID="${HORIX_BUILD_ID:-$(date -u +%Y%m%d%H%M%S)}"
python3 -I - "$SITE/index.html" "$BUILD_ID" <<'PY'
import sys
from pathlib import Path

path = Path(sys.argv[1])
html = path.read_text(encoding="utf-8")
path.write_text(html.replace("<head>", f'<head>\n  <meta name="horix-build" content="{sys.argv[2]}">', 1), encoding="utf-8")
PY
cat > "$SITE/.htaccess" <<'CONFIG'
<IfModule mod_headers.c>
  <FilesMatch "\\.(json|html|css|js)$">
    Header set Cache-Control "no-cache"
  </FilesMatch>
</IfModule>
CONFIG

ZIP="$OUT/horix-launcher-$VERSION-web.zip"
rm -f "$ZIP"
(cd "$WORK/site" && zip -qr9 "$ZIP" horix-launcher)
echo "wrote $ZIP"
