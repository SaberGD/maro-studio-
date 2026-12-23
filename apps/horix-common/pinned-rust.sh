#!/usr/bin/env bash
# pinned-rust.sh <source dir> [target...]: a source with a rust-toolchain.toml (PhotoCraft 0.24,
# VectorCraft 0.27) builds with the Rust release it pins, not the runner's stable. Install that
# release once, before the build: trunk starts several cargo and rustc at the same time, and when
# each of them installs it, they delete each other's downloads. The extra targets go to it too.
set -euo pipefail
cd "${1:?usage: pinned-rust.sh <source dir> [target...]}"; shift
command -v rustup >/dev/null 2>&1 || exit 0
if [ -f rust-toolchain.toml ]; then rustup toolchain install || rustup show; fi
if [ $# -gt 0 ]; then rustup target add "$@"; fi
rustc --version
