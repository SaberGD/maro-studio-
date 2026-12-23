#!/usr/bin/env bash
# Release build of one package for both Macs (Apple Silicon and Intel), one after the other.
#
# Usage: apps/horix-common/mac-build.sh <source dir> <package>
#
# The hosted Mac has 3 cores and 7 GB of memory. The two builds at once, each with ThinLTO over the
# whole program, need far more since the December 2026 sources, and spend their time swapping until
# the job's time limit. Without cross-crate LTO, and with a crate cut in 16, each fits.
set -euo pipefail
export CARGO_PROFILE_RELEASE_LTO="${CARGO_PROFILE_RELEASE_LTO:-false}"
export CARGO_PROFILE_RELEASE_CODEGEN_UNITS="${CARGO_PROFILE_RELEASE_CODEGEN_UNITS:-16}"
cd "$1"
for t in aarch64-apple-darwin x86_64-apple-darwin; do
  echo "mac build: $2 for $t ($(date -u +%H:%M))"
  cargo build --release --locked -p "$2" --target "$t"
done
