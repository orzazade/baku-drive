#!/bin/sh
# Makes every sound again from source/, with sounds.json, SOURCES.md and the sheet of pictures. About a minute.
set -eu
cd "$(dirname "$0")"
./cargo.sh build --release --locked
tool="${CARGO_TARGET_DIR:-${TMPDIR:-/tmp}/baku-sound-tool}/release/sound-tool"
nice "$tool" build .
pictures="${1:-${TMPDIR:-/tmp}/baku-sound-pictures}"
nice "$tool" draw . "$pictures"
cp "$pictures/sheet.png" sheet.png
echo "one picture per sound: $pictures"
