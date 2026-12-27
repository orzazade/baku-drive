#!/bin/sh
# Baku Drive: downloads the finished game, checks it and starts it.
#   curl -fsSL https://raw.githubusercontent.com/orzazade/baku-drive/main/play.sh | sh
# It lands in ~/Applications/BakuDrive. To remove it, put that folder in the bin.
set -eu
from=${BAKU_FROM:-https://github.com/orzazade/baku-drive/releases/latest/download}
to=${BAKU_TO:-$HOME/Applications/BakuDrive}
stop() { echo "$1" >&2; exit 1; }

[ "$(uname -s)" = Darwin ] || stop "There is no version of Baku Drive for this computer yet. Nothing was downloaded."
[ "$(uname -m)" = arm64 ] || stop "There is no version of Baku Drive for this computer yet. Nothing was downloaded."
[ "$(sw_vers -productVersion | cut -d. -f1)" -ge 14 ] || stop "The system of this computer is too old for Baku Drive. Update it and run the same line again."
memory=$(($(sysctl -n hw.memsize) / 1073741824))
[ "$memory" -ge 32 ] || echo "This computer has $memory GB of memory. The game uses about 20 GB, so it will be slow here."

part=$(mktemp -d "${TMPDIR:-/tmp}/bakudrive.XXXXXX"); trap 'rm -rf "$part"' EXIT; trap 'exit 1' INT TERM
curl -fsSL "$from/BakuDrive-game.sums" -o "$part/sums" || stop "No download found at $from"
version=$(shasum -a 256 "$part/sums" | cut -c1-12)
if [ -f "$to/version" ] && [ "$(cat "$to/version")" = "$version" ]; then echo "Baku Drive is here already."; open "$to/BakuDrive.app"; exit 0; fi

mkdir -p "$to"
free=$(($(df -k "$to" | tail -1 | awk '{print $4}') / 1048576))
[ "$free" -ge 12 ] || stop "Baku Drive needs 12 GB of free disk, this computer has $free GB."
count=$(wc -l < "$part/sums" | tr -d ' ')
echo "Baku Drive: $count files, about 9 GB in all."

# Each file is checked before it is unpacked, and thrown away after, so the download never takes much more room than the game.
rm -rf "$to/new"; mkdir "$to/new"
{
  n=0
  while read -r sum name; do
    n=$((n + 1)); try=1
    while :; do
      echo "File $n of $count" >&2
      if curl -fL --progress-bar -C - "$from/$name" -o "$part/$name" && [ "$(shasum -a 256 "$part/$name" | cut -d' ' -f1)" = "$sum" ]; then break; fi
      [ $try -lt 4 ] || { echo "File $n did not arrive whole. Run the same line again." >&2; exit 1; }
      try=$((try + 1)); rm -f "$part/$name"; sleep 3
    done
    cat "$part/$name"; rm -f "$part/$name"
  done < "$part/sums"
} | tar -xf - -C "$to/new" || stop "The game could not be unpacked. Run the same line again."
[ -x "$to/new/BakuDrive.app/Contents/MacOS/BakuDrive" ] || stop "The download is not complete. Run the same line again."
codesign --verify "$to/new/BakuDrive.app" 2>/dev/null || stop "The game was damaged on the way. Run the same line again."

rm -rf "$to/BakuDrive.app"; mv "$to/new/BakuDrive.app" "$to/"; rmdir "$to/new"; echo "$version" > "$to/version"
echo "Done. Baku Drive is in $to"
echo "Keys: W and S gas and brake, A and D steer, Space handbrake, Tab camera, R back to the road, Cmd+Q ends the game."
echo "The first start takes about a minute: the system looks through the game first. F11 fills the screen."
open "$to/BakuDrive.app"
