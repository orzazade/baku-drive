#!/bin/sh
# Ends with SOUNDS OK and 0, or names what is wrong and ends with 1.
set -eu
cd "$(dirname "$0")"
./cargo.sh build --release --locked --quiet
exec nice "${CARGO_TARGET_DIR:-${TMPDIR:-/tmp}/baku-sound-tool}/release/sound-tool" check "${1:-.}"
