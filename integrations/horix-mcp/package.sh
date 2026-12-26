#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
npm test
out="$(mktemp -d)"
mkdir "$out/HORIX-Connect"
cp horix.cjs README.md Setup* "$out/HORIX-Connect/"
find node_modules -type f -iname 'license*' -print0 | sort -z | while IFS= read -r -d '' license; do
  printf '\n--- %s ---\n' "$license"
  cat "$license"
done > "$out/HORIX-Connect/Third-party-notices.txt"
(cd "$out" && zip -qr HORIX-Connect-0.2.0.zip HORIX-Connect)
cp "$out/HORIX-Connect-0.2.0.zip" "${1:-.}/"
