#!/usr/bin/env bash
# Usage: package.sh <output folder>
set -euo pipefail
out="$(cd "$1" && pwd)"
cd "$(dirname "$0")"
for name in HORIX-MCP HORIX-Design-MCP-Mac; do
  rm -f "$out/$name.zip"
  # Only the files in git: a run leaves node_modules, designs and local settings behind.
  git ls-files "$name" | zip -qX "$out/$name.zip" -@
done
