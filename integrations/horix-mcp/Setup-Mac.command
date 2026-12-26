#!/bin/bash
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
command -v node >/dev/null || { echo "Install Node.js LTS from nodejs.org first."; exit 1; }
node horix.cjs --setup
