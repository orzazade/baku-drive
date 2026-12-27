#!/bin/bash
# Builds and checks all ten towers: run.sh <folder>. The checks take one core each, so three run side by side under one lock. `measure` as second word prints the outer lines instead, for lines.json.
set -u -o pipefail
here=$(cd "$(dirname "$0")" && pwd); T=$1; mkdir -p "$T"; export here T
flock /tmp/baku-build.lock nice blender -b --factory-startup --python-exit-code 1 -P "$here/build.py" -- all="$T" > "$T/build.log" 2>&1 || { tail -5 "$T/build.log"; exit 1; }
[ "${2:-}" = measure ] && { for i in $(seq 1 10); do blender -b --factory-startup --python-exit-code 1 -P "$here/check.py" -- "$T/GrandHayat$i.glb" measure=1 2>/dev/null | /usr/bin/grep '^{' | sed "s/^/GrandHayat$i /"; done; exit; }
one() { f=$T/GrandHayat$1; nice blender -b --factory-startup --python-exit-code 1 -P "$here/check.py" -- "$f.glb" hit="${f}Hit.glb" > "$f.check" 2>&1; e=$?; echo "GrandHayat$1 exit $e, $(/usr/bin/grep -E '^(ALL GOOD|FAILED)' "$f.check")"; /usr/bin/grep -A4 '^FAIL ' "$f.check"; return $e; }
export -f one
seq 1 10 | flock /tmp/baku-build.lock xargs -P 3 -I{} bash -c 'one {}'
