#!/usr/bin/env bash
# Build Horix Video (rebranded FilmCraft) for the web and zip it for hosting.
#
# Usage: apps/horix-video/build.sh [filmcraft-source.tar.gz]
#   default source: archive/filmcraft/filmcraft-source-0.21.1.tar.gz
# Needs: Rust >= 1.95 with the wasm32-unknown-unknown target, wasm-bindgen-cli (version in Cargo.lock),
# python3, git, zip; wasm-opt and brotli make it smaller when installed.
# Output: deploy/horix-video/horix-video-<version>-web.zip (a static site; any URL path works).
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
SRC_TGZ="${1:-$REPO/archive/filmcraft/filmcraft-source-0.21.1.tar.gz}"
WORK="${HORIX_VIDEO_WORK:-$REPO/.horix-build/video}"
OUT="$REPO/deploy/horix-video"

rm -rf "$WORK/src" "$WORK/site"
mkdir -p "$WORK/src" "$WORK/site" "$OUT"
tar -xzf "$SRC_TGZ" -C "$WORK/src" --strip-components=1
VERSION="$(awk '/^\[/{p=($0=="[workspace.package]");next} p&&$1=="version"{gsub(/[" ]/,"",$3);print $3;exit}' "$WORK/src/Cargo.toml")"

python3 -I "$HERE/rebrand.py" "$WORK/src"

# craft-fonts: the browser has no system fonts to fall back to, so Arabic needs its face in the build.
CRAFT_FONTS_DIR="$("$HERE/../horix-common/craft-fonts.sh" "$WORK/src" "$WORK")"
export CRAFT_FONTS_DIR CRAFT_FONTS_REQUIRED=1
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$WORK/target}"
(cd "$WORK/src" && cargo xtask web)

SITE="$WORK/site/horix-video"
mkdir -p "$SITE"
cp -R "$CARGO_TARGET_DIR/web/dist/." "$SITE/"
BUILD_ID="${HORIX_BUILD_ID:-$(date -u +%Y%m%d%H%M%S)}"
python3 -c 'import sys; p, b = sys.argv[1:3]; t = open(p, encoding="utf-8").read(); open(p, "w", encoding="utf-8").write(t.replace("<head>", "<head>\n  <meta name=\"horix-build\" content=\"" + b + "\">", 1))' "$SITE/index.html" "$BUILD_ID"
# HORIX's loading screen: its fonts, and the WebAssembly size for its progress.
"$HERE/../horix-common/loader-site.sh" "$SITE"
cp "$WORK/src/packaging/web/.htaccess" "$WORK/src/packaging/web/_headers" "$SITE/"
# Pre-compressed WebAssembly (the host does not compress it on the fly), served by .htaccess to
# browsers that accept it; deploy-static.sh checks each encoding and drops the block if needed.
for w in "$SITE"/*.wasm; do
  gzip -9 -k -f "$w"
  if command -v brotli >/dev/null 2>&1; then brotli -q 11 -f -k "$w"; fi
done
{ echo; cat "$HERE/../horix-common/htaccess-compressed-wasm"; } >> "$SITE/.htaccess"
# Licence obligations: the licence texts and the third-party notices, as plain files.
cp "$WORK/src/LICENSE-MIT" "$WORK/src/LICENSE-APACHE" "$WORK/src/NOTICE" "$SITE/"
cp "$HERE/assets/app-icon/favicon.svg" "$SITE/horix-video-icon.svg"

ZIP="$OUT/horix-video-$VERSION-web.zip"
rm -f "$ZIP"
(cd "$WORK/site" && zip -qr9 "$ZIP" horix-video)
echo "wrote $ZIP"
ls -l "$ZIP"
