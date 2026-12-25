#!/bin/zsh -f
# Open street photos that look at one place in Baku (Mapillary, CC BY-SA 4.0).
# tools/photos.zsh <lat> <lon> [metres 40] [how many 12] [oldest year]
# Answer: target/photos/<lat>_<lon>/ with sheet.jpg, the photos and CREDITS.txt
set -e
here=${0:A:h:h}
[[ $# -ge 2 ]] || { print -u2 "usage: photos.zsh <lat> <lon> [metres] [how many] [oldest year]"; exit 2 }
cargo build --release --quiet --manifest-path $here/tools/streetphotos/Cargo.toml
$here/tools/streetphotos/target/release/streetphotos $here/mapdata/source/mapillary-photos-2026-12-24.json.gz $here/target/photos/$1_$2 "$@"
