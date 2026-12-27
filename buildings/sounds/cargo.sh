#!/bin/sh
# cargo for the tool. Uses the one on this machine, or else the rust image of docker (a Linux laptop has no cargo).
set -eu
here=$(cd "$(dirname "$0")" && pwd)
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-${TMPDIR:-/tmp}/baku-sound-tool}"
mkdir -p "$CARGO_TARGET_DIR"
if command -v cargo >/dev/null 2>&1; then
  cd "$here/tool" && exec nice cargo "$@"
fi
exec docker run --rm --cpus 6 -u "$(id -u):$(id -g)" -e CARGO_HOME=/target/home -e CARGO_TARGET_DIR=/target \
  -v "$here/tool:/tool" -v "$CARGO_TARGET_DIR:/target" -w /tool rust:1.94.1-bookworm nice cargo "$@"
