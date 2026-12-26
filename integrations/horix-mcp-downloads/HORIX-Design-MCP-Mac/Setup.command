#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$PATH"
if ! command -v node >/dev/null || ! command -v npm >/dev/null; then
 echo "Install Node.js 22 or newer with npm from nodejs.org and reopen Setup.command."
 exit 1
fi
node -e 'if(parseInt(process.versions.node)<22)throw Error("Node.js 22+ required")'
npm install --ignore-scripts --include=optional --no-audit --no-fund
node --test test.mjs
node demo.mjs
node setup.mjs "$@"
